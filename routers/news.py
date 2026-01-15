from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from utils.db_conf import get_db
from curd import news




router = APIRouter(
    prefix="/api/news",  # 设置路由前缀，该路由器下的所有路径都会自动加上此前缀
    tags=["news"]  # 设置API标签，用于在API文档中对相关接口进行分组 可选
)


@router.get("/categories")
async def read_categories(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    """
        获取新闻分类列表接口
        Args:
            skip (int, optional): 跳过的记录数，用于分页，默认为0
            limit (int, optional): 返回的记录数限制，用于分页，默认为100
            db (AsyncSession): 通过依赖注入获取的数据库会话对象
        Example:
            GET /api/news/categories
            GET /api/news/categories?skip=0&limit=10
    """
    categories = await news.get_categories(db, skip=skip, limit=limit)
    return  {
        "code": 200,
        "message": "success",
        "data": categories
    }


@router.get("/list")
async def read_news(category_id: int = Query(..., alias="categoryId"), page: int = Query(default=1),page_size: int = Query(default=10, alias="pageSize", le=100),db: AsyncSession = Depends(get_db)):
    """
         获取新闻列表接口（支持分页和分类筛选）

        Args:
            category_id (int): 分类ID，必填参数，通过查询参数categoryId传入
            page (int, optional): 页码，从1开始，默认为第1页
            page_size (int, optional): 每页显示的新闻数量，最大值为100，默认为10
            db (AsyncSession): 通过依赖注入获取的数据库会话对象

        Example:
            GET /api/news/list?categoryId=1
            GET /api/news/list?categoryId=1&page=2&pageSize=20
        """
    skip = (page - 1) * page_size
    limit = page_size

    # 获取新闻列表
    news_list = await news.get_news_list(db, skip=skip, limit=limit, category_id=category_id)

    # 获取总数
    total_count = await news.get_news_count(db, category_id=category_id)

    # 计算是否有更多
    has_more = (skip + len(news_list)) < total_count

    return {
        "code": 200,
        "message": "success",
        "data": {
            "news_list": news_list,
            "total_count": total_count,
            "has_more": has_more
        }
    }


@router.get("/detail")
async def read_news_detail(news_id: int=Query(..., alias="id"), db: AsyncSession = Depends(get_db)):
    """
        获取新闻详情接口

        Args:
            news_id (int): 新闻ID，必填参数，通过查询参数id传入
            db (AsyncSession): 通过依赖注入获取的数据库会话对象
        Example:
            GET /api/news/detail?id=1
    """

    new = await news.get_news(db, news_id)
    if not news:
        raise HTTPException(status_code=404, detail="新闻不存在")

    # 增加浏览量
    await news.increment_views(db, news_id)

    # 获取相关新闻
    related_news = await news.get_related_news(db, news_id, new.category_id)
    # data = {
    #     # model_validate()方法将orm对象转换为pydantic模型对象，
    #     # model_dump()方法将pydantic模型对象转换为dict类型
    #     **NewsInfoResponse.model_validate(news_info).model_dump(),
    #     "relatedNews": [RelatedNewsInfo.model_validate(news) for news in related_news]
    # }
    return {
        "code": 200,
        "message": "success",
        "data": {
            "id": new.id,
            "title": new.title,
            "content": new.content,
            "image": new.image,
            "author": new.author,
            "publishTime": new.publish_time,  # 注意字段名映射
            "categoryId": new.category_id,  # 注意字段名映射
            "views": new.views,
            "relatedNews": related_news
        }
    }

