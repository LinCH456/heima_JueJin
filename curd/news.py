from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from sqlalchemy import select,func
from models.news import Category,News
from models.news import Category
from sqlalchemy import select,func,update
from sqlalchemy.exc import NoResultFound

async def get_categories(db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Category]:
    """
        获取新闻分类列表，支持分页

    Args:
        db (AsyncSession): SQLAlchemy异步数据库会话对象
        skip (int, optional): 跳过的记录数，用于分页，默认为0
        limit (int, optional): 返回的记录数限制，用于分页，默认为100

    Returns:
        List[Category]: 返回分类对象列表，每个元素都是Category模型实例

    Example:
        # 获取前100个分类
        categories = await get_categories(db, skip=0, limit=100)

        # 获取第2页分类（每页10条）
        second_page_categories = await get_categories(db, skip=10, limit=10)

    """
    stmt = select(Category).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()

async def get_news_list(db: AsyncSession,skip: int = 0,limit: int = 20,category_id: int = None) -> List[News]:
    """
        获取新闻列表，支持分页和分类筛选

    Args:
        db (AsyncSession): SQLAlchemy异步数据库会话对象
        skip (int, optional): 跳过的记录数，用于分页，默认为0
        limit (int, optional): 返回的记录数限制，用于分页，默认为20
        category_id (Optional[int], optional): 分类ID，如果提供则只返回该分类下的新闻，
                                             如果为None则返回所有新闻，默认为None

    Returns:
        List[News]: 返回新闻对象列表，每个元素都是News模型实例

    Example:
        # 获取所有新闻的前20条
        all_news = await get_news_list(db)

        # 获取分类ID为1的前10条新闻
        categorized_news = await get_news_list(db, skip=0, limit=10, category_id=1)

        # 获取所有新闻的第2页（每页20条）
        second_page_news = await get_news_list(db, skip=20, limit=20)
    """
    query = select(News)

    if category_id:
        query = query.where(News.category_id == category_id)

    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()




async def get_news_count(db: AsyncSession, category_id: int = None) -> int:
    """
        获取新闻总数，可选择性地按分类筛选

    Args:
        db (AsyncSession): SQLAlchemy异步数据库会话对象
        category_id (Optional[int], optional): 分类ID，如果提供则只统计该分类下的新闻数量，
                                              如果为None则统计所有新闻数量，默认为None

    Returns:
        int: 满足条件的新闻总数

    Example:
        # 获取所有新闻总数
        total_count = await get_news_count(db)

        # 获取分类ID为1的新闻数量
        category_count = await get_news_count(db, category_id=1)
    """
    query = select(func.count(News.id))
    if category_id:
        query = query.where(News.category_id == category_id)
    result = await db.execute(query)
    return result.scalar_one()




async def get_news(db: AsyncSession, news_id: int):
    """
        根据新闻ID获取单条新闻详情

        Args:
            db (AsyncSession): SQLAlchemy异步数据库会话对象
            news_id (int): 新闻的唯一标识ID

        Returns:
            Optional[News]: 返回对应的新闻对象，如果新闻不存在则返回None

        Example:
            # 获取ID为1的新闻
            news = await get_news(db, news_id=1)
            if news:
                print(f"新闻标题: {news.title}")
            else:
                print("新闻不存在")
    """
    try:
        stmt = select(News).where(News.id == news_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()
    except NoResultFound:
        return None

async def increment_views(db: AsyncSession, news_id: int):
    """
    增加新闻浏览量

    Args:
        db: 数据库会话
        news_id: 新闻ID

    Returns:
        bool: 更新成功返回True，新闻不存在返回False
    """
    # 使用UPDATE语句直接更新
    result = await db.execute(
        update(News)
        .where(News.id == news_id)
        .values(views=News.views + 1)
    )

    # 提交更改
    await db.commit()

    # 检查是否有行被更新
    if result.rowcount > 0:
        return True
    else:
        return False


async def get_related_news(db: AsyncSession, news_id: int, category_id: int, limit: int = 5):
    """
    获取相关新闻

    Args:
        db: 数据库会话
        news_id: 当前新闻ID
        category_id: 当前新闻分类ID
        limit: 返回相关新闻数量限制

    Returns:
        相关新闻列表
    """


    # 查询同分类下的其他新闻，排除当前新闻
    query = select(News).where(
        News.id != news_id,
        News.category_id == category_id
    ).order_by(
        News.views.desc(),
        News.publish_time.desc()
    ).limit(limit)

    result = await db.execute(query)
    related_news = result.scalars().all()

    # 转换为字典格式返回
    return [
        {
            "id": news.id,
            "title": news.title,
            "content": news.content,
            "image": news.image,
            "author": news.author,
            "publishTime": news.publish_time,
            "categoryId": news.category_id,
            "views": news.views
        }
        for news in related_news
    ]