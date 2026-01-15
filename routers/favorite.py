from fastapi import APIRouter, Depends, Header, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from utils.db_conf import get_db
from starlette import status
from curd import users
from curd import favorite

router = APIRouter(
    prefix="/api/favorite",
    tags=["favorite"]
)


@router.get("/check")
async def check_facorite_status(
        news_id: int = Query(..., alias="newsId"),
        db: AsyncSession = Depends(get_db),
        authorization: str = Header(...)
):
    """
       检查用户是否已收藏指定新闻

       Args:
           news_id: 新闻ID
           authorization: Authorization请求头(用户令牌)
           db: 数据库会话

       Returns:
           dict: 包含收藏状态的响应
       """

    try:
        token = authorization
        user = await users.get_user_by_token(db, token)
        if user is None:
            return {
                "code": status.HTTP_401_UNAUTHORIZED,
                "message": "Invalid token",
                "data": {}
            }
        is_favorite = await favorite.is_news_favorited(db, user.id, news_id)
        return {
            "code": 200,
            "message": "success",
            "data": {"is_favorite": is_favorite}
        }

    except HTTPException:
        # 重新抛出自定义异常
        raise
    except Exception as e:
        # 处理其他异常
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="检查收藏状态失败，请稍后重试"
        )


@router.post("/add")
async def add_favorite(
        data: dict,
        authorization: str = Header(...),
        db: AsyncSession = Depends(get_db)
):
    """

    :param data:
    :param authorization:
    :param db:
    :return:
    """
    try:
        token = authorization
        user = await users.get_user_by_token(db, token)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="无效的认证令牌或令牌已过期"
            )
        # 添加收藏
        result = await favorite.add_favorite(db, user.id, data.get("newsId"))
        return {
            "code": 200,
            "message": "success",
            "data": {
                "id": result.id,
                "userId": result.user_id,
                "newsId": result.news_id,
                "createTime": result.created_at.isoformat()
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="服务器内部错误"
        )


@router.delete("/remove")
async def remove_favorite(
        newsId: int = Query(..., alias="newsId"),  # 使用Query参数
        authorization: str = Header(...),
        db: AsyncSession = Depends(get_db)
):
    """
       移除收藏

       Args:
           newsId: 新闻ID
           authorization: Authorization请求头(用户令牌)
           db: 数据库会话

       Returns:
           dict: 移除收藏的响应
       """
    try:
        token = authorization
        user = await users.get_user_by_token(db, token)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="无效的认证令牌或令牌已过期"
            )
        result = await favorite.remove_favorite(db, user.id, newsId)
        if result["code"] == 404:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="未找到收藏记录"
            )
        elif result["code"] == 200:
            return {
                "code": 200,
                "message": "取消收藏成功",
                "data": {}
            }

        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="服务器内部错误"
        )


# 获取收藏列表
@router.get("/list")
async def get_favorite(
        db: AsyncSession = Depends(get_db),
        authorization: str = Header(...),
        page: int = Query(1, ge=1),
        pageSize: int = Query(10, ge=1, le=100),

):
    token = authorization
    user = await users.get_user_by_token(db, token)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证令牌或令牌已过期"
        )
    news_list = await favorite.get_favorite_list(
        db, user.id, page, pageSize
    )
    return {
        "code": 200,
        "message": "获取收藏新闻列表成功",
        "data": news_list
    }
