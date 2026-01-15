from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from models.favorite import Favorite
from models.news import News


## 检查用户是否收藏了指定新闻
async def is_news_favorited(db: AsyncSession, user_id: int, news_id: int) -> bool:
    """
    检查用户是否收藏了指定新闻
    """
    query = select(Favorite).where(
        Favorite.user_id == user_id,
        Favorite.news_id == news_id
    )
    result = await db.execute(query)
    return result.scalar_one_or_none() is not None


## 添加收藏
async def add_favorite(db: AsyncSession, user_id: int, news_id: int) -> Favorite:
    """

    :param db:
    :param user_i:
    :param news_id:
    :return:
    """

    try:
        favorite = Favorite(
            user_id=user_id,
            news_id=news_id
        )
        db.add(favorite)
        await db.commit()
        await db.refresh(favorite)
        return favorite
    except Exception as e:
        await db.rollback()
        raise e


## 取消收藏
async def remove_favorite(db: AsyncSession, user_id: int, news_id: int) -> dict:
    """
    移除收藏

     """
    try:
        # 查找收藏记录
        query = delete(Favorite).where(
            Favorite.user_id == user_id,
            Favorite.news_id == news_id
        )

        result = await db.execute(query)
        await db.commit()

        # 先检查收藏是否存在
        exists_query = select(Favorite).where(
            Favorite.user_id == user_id,
            Favorite.news_id == news_id
        )
        existing_favorite = await db.execute(exists_query)
        existing_favorite = existing_favorite.scalar_one_or_none()

        if existing_favorite:
            return {
                "code": 404,
                "message": "失败",
                "data": None
            }
        else:
            return {
                "code": 200,
                "message": "取消收藏成功",
                "data": None
            }
    except Exception as e:
        await db.rollback()
        raise e


## 获取收藏列表
async def get_favorite_list(
        db: AsyncSession,
        user_id: int,
        page: int = 1,
        page_size: int = 10
) -> dict:
    try:
        offset = (page - 1) * page_size  # 计算偏移量
        # 创建查询 收藏记录总数
        count_query = select(Favorite).where(Favorite.user_id == user_id)
        count = await db.execute(count_query)
        total_count = len(count.scalars().all())
        # 创建查询 收藏的新闻列表（带分页）
        query = (select(Favorite)
                 .where(Favorite.user_id == user_id)
                 .order_by(Favorite.created_at.desc())
                 .offset(offset)
                 .limit(page_size)
                 )
        result = await db.execute(query)
        favorites = result.scalars().all()
        # 构造返回的新闻列表
        favorite_list = []
        for favorite in favorites:
            news_query = select(News).where(News.id == favorite.news_id)
            news_result = await db.execute(news_query)
            news = news_result.scalar_one_or_none()
            if news:
                favorite_list.append({
                    "id": news.id,
                    "title": news.title,
                    "description": news.description or "",
                    "image": news.image or "",
                    "author": news.author or "",
                    "publishTime": news.publish_time.isoformat() if news.publish_time else "",
                    "categoryId": news.category_id,
                    "views": news.views,
                    "favoriteTime": favorite.created_at.isoformat()

                })
        has_more = total_count > page * page_size  # 判断是否有更多数据
        return {
            "code": 200,
            "message": "success",
            "data": {
                "totalCount": total_count,
                "hasMore": has_more,
                "list": favorite_list
            }
        }

    except Exception as e:
        await db.rollback()
        raise e
