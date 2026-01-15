import redis.asyncio as  redis
import json
from typing import Any,Optional

# redis配置
REDIS_HOST = "localhost"
REDIS_PORT = 6379
REDIS_DB=0

redis_client=redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    db=REDIS_DB
    ,decode_responses=True

)

def get_redis_client():
    return redis_client

# 缓存操作
async def set_cache(key:str,value:Any,expire:int =3600) ->bool:
    """
    设置缓存
    Args:
         key:缓存键
         value:缓存值
         expire:过期时间(秒),默认一小时
    Returns:
        bool:设置成功返回true，否则返回False
    """
    try:
        if isinstance(value,(dict,list)):
            value = json.dumps(value)
        await redis_client.set(key,value,expire)
        return True
    except Exception as e:
        print(f"设置缓存失败{e}")
        return False

async def get_cache(key:str) ->Optional[str]:
    """
    获取缓存
    Args:
        key:缓存键
    Returns:
        str:缓存值
    """
    try:
        return await redis_client.get(key)
    except Exception as e:
        print(f"获取缓存失败{e}")
        return None

async def get_json_cache(key:str) ->Any:
    """
    获取缓存
    Args:
        key:缓存键
    Returns:
        Any:缓存值
    """
    try:
        data = await redis_client.get(key)
        if data:
            return json.loads(data)
    except Exception as e:
        print(f"获取缓存失败{e}")
        return None


async def delete_cache(key:str) ->bool:
    """
    删除缓存
    Args:
        key:缓存键
    Returns:
        bool:是否删除成功
    """
    try:
        return bool(await redis_client.delete(key))
    except Exception as e:
        print(f"删除缓存失败{e}")
        return False

async def delete_cache_by_pattern(pattern:str)->int:
    """
    Args:
        pattern:缓存键模式，如“news:list:*"

    Returns:
        int:删除的缓存数量

    """
    try:
        keys=[]
        async for key in redis_client.scan_iter(match=pattern):
            keys.append(key)
            if keys:
                await redis_client.delete(*keys)
            return  0
    ## 批量删除
    # keys = list(r.scan_iter(match="temp:*"))
    # if keys:
    #     r.delete(*keys)
    #     print(f"批量删除 {len(keys)} 个键")
    except Exception as e:
        print(f"删除缓存失败{e}")
        return 0

async def exists_cache(key: str) -> bool:
    """
    检查缓存是否存在

    Args:
        key: 缓存键

    Returns:
        bool: 存在返回True，否则返回False
    """
    try:
        return bool(await redis_client.exists(key))
    except Exception as e:
        print(f"检查缓存存在性失败: {e}")
        return False
