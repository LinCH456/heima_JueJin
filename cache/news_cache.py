from typing import Optional,List,Dict,Any
from models.news import News,Category
from utils.cache_conf import *

NEWS_DETAIL_PREFIX="news:detail:" #新闻详情缓存前缀
NEWS_LIST_PREFIX="news:list:" #新闻列表缓存前缀
CATEGORIES_KEY="NEWS:categorites" #分类缓存键


async  def cache_news_detail(news_id:int,news_data:Dict[str,Any],expire:int=3600):
    """
    缓存新闻详情
    Args:
        news_id:新闻呢id
        news_data:新闻数据字典
        expire:过期时间
    Returns：
        bool:缓存成功返回True
    """
    key = f"{NEWS_DETAIL_PREFIX}{news_id}"
    return await set_cache(key,news_data,expire)

async def get_cached_news_detail(news_id:int)->Optional[Dict[str,Any]]:

    """
    获取缓存的新闻详情
    Args:
        news_id:新闻ID
    Returns:
        Dict[str,Any]:新闻详情数据字典
    """
    key = f"{NEWS_DETAIL_PREFIX}{news_id}"
    return await get_json_cache(key)


async def cache_news_list(category_id: Optional[int], page: int, size: int,
                    news_list: List[Dict[str, Any]], expire: int = 1800) -> bool:
    """
    缓存新闻列表
    Args:
        category_id: 分类ID，可选
        page: 页码，可选
        size: 每页数量，可选
        news_list: 新闻列表数据
        expire: 过期时间
    Returns:
        bool: 缓存成功返回True
    """
    category_part=category_id if category_id is not None else "all"
    key = f"{NEWS_LIST_PREFIX}{category_part}:{page}:{size}"
    return await set_cache(key, news_list, expire)


async def get_cached_news_list(category_id: Optional[int], page: int, size: int) -> Optional[List[Dict[str, Any]]]:
    """
    获取缓存的新闻列表
    Args:
        category_id: 分类ID
        page: 页码
        size: 每页数量
    Returns:
        List[Dict[str, Any]]: 新闻列表数据
    """
    category_part=category_id if category_id is not None else "all" #分类ID
    key = f"{NEWS_LIST_PREFIX}{category_part}:{page}:{size}"
    return await get_json_cache(key)

async def cache_categories(categories_data: List[Dict[str, Any]], expire: int = 7200) -> bool:
    """
    缓存新闻分类列表

    Args:
        categories_data: 分类数据列表
        expire: 过期时间（秒）

    Returns:
        bool: 缓存成功返回True
    """
    return await set_cache(CATEGORIES_KEY, categories_data, expire)


async def get_cached_categories() -> Optional[List[Dict[str, Any]]]:
    """
    获取缓存的新闻分类列表

    Returns:
        Optional[List[Dict[str, Any]]]: 分类数据列表，不存在则返回None
    """
    return await get_json_cache(CATEGORIES_KEY)