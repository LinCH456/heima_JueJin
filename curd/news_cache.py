from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from models.news import News, Category
from cache.news_cache import *

# 获取新闻详情
async def get_news_by_id(db: AsyncSession, news_id: int) -> Optional[News]:
    # 先尝试从缓存获取
    cached_news = await get_cached_news_detail(news_id)
    if cached_news:
        return News(**cached_news)  ##   **cached_news：将查询结果字典转换为News对象

    # 缓存未命中，查询数据库
    result = await db.execute(select(News).where(News.id == news_id))
    news = result.scalar_one_or_none()

    # 如果查询到数据，存入缓存
    if news:
        await cache_news_detail(news_id, news.to_dict())

    return news

# 获取新闻列表
async def get_news_list(
        db: AsyncSession,
        category_id: Optional[int] = None,
        skip: int = 0,
        limit: int = 10
) -> List[News]:
    # 先尝试从缓存获取
    page = skip // limit + 1
    cached_list = await get_cached_news_list(category_id, page, limit)
    if cached_list:
        return [News(**item) for item in cached_list]

    # 缓存未命中，查询数据库
    query = select(News)
    if category_id:
        query = query.where(News.category_id == category_id)
    query = query.offset(skip).limit(limit)

    result = await db.execute(query)
    news_list = result.scalars().all()

    # 如果查询到数据，存入缓存
    if news_list:
        news_data = [news.to_dict() for news in news_list]
        await cache_news_list(category_id, page, limit, news_data)

    return news_list

# 获取新闻分类
async def get_categories(db: AsyncSession) -> List[Category]:
    # 先尝试从缓存获取
    cached_categories = await get_cached_categories()
    if cached_categories:
        return [Category(**item) for item in cached_categories]

    # 缓存未命中，查询数据库
    result = await db.execute(select(Category))
    categories = result.scalars().all()

    # 如果查询到数据，存入缓存
    if categories:
        categories_data = [cat.to_dict() for cat in categories]
        await cache_categories(categories_data)

    return categories
