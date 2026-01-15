from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status
import curd.users as users
from utils.db_conf import get_db
from schemas.users import *
router=APIRouter(
    prefix="/api/user",
    tags=["user"]
)

@router.post("/register")
async def register_user(user_data:UserRegisterRequest,db:AsyncSession=Depends(get_db)):
    """
    用户注册接口
    Args:
        user_data: 用户注册请求数据
        db: 数据库会话

    return:
            UserRegisterResponse: 注册成功响应

    """
    try:
        # 检查用户名是否已存在
        existing_user = await users.get_user_by_username(db, user_data.username)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名已存在"
            )

        # 调用CRUD函数创建用户
        user = await users.create_user(db, user_data)

        # 创建访问令牌
        token = await users.create_user_token(db, user.id)

        # 返回成功响应（包含token）
        return {
            "code": 200,
            "message": "注册成功",
            "data": {
                "token": token,
                "userInfo": {
                    "id": user.id,
                    "username": user.username,
                    "bio": user.bio,
                    "avatar": user.avatar
                }
            }
        }
    except IntegrityError as e:
        # 处理数据库约束违反错误
        await db.rollback()
        if "username_UNIQUE" in str(e):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名已存在"
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="注册失败，请稍后重试1"
            )
    except HTTPException:
        # 重新抛出自定义异常
        raise
    except Exception as e:
        # 处理其他异常
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="注册失败，请稍后重试"
        )

@router.post("/login")
async def login_user(
        login_data:UserLoginRequest,
        db:AsyncSession=Depends(get_db)
):
    """
    用户登录接口
    Args:
        login_data: 用户登录请求数据
        db: 数据库会话
    return:
            UserLoginResponse: 登录成功响应
    """
    user=await users.authenticate_user(db,login_data.username,login_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误")
    # 创建访问令牌
    token=await users.create_user_token(db,user.id)
    return {
        "code": 200,
        "message": "登录成功",
        "data": {
            "token": token,
            "userInfo": {
                "id": user.id,
                "username": user.username,
                "nickname":user.nickname,
                "avatar": user.avatar
                ,
                "bio": user.bio
            }
        }
    }

@router.get("/info", response_model=dict)
async def get_user_info(
        authorization: str = Header(...),
        db: AsyncSession = Depends(get_db)
):

    """"
    获取当前登录用户信息

    Args:
        authorization: Authorization请求头
        db: 数据库会话

    Returns:
    """
    token=authorization
    # 根据令牌获取用户
    user = await users.get_user_by_token(db, token)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证令牌或令牌已过期"
        )
    return {
        "code": 200,
        "message": "获取用户信息成功",
        "data": {
            "id": user.id,
            "username": user.username,
            "nickname": user.nickname,
            "avatar": user.avatar,
            "gender": user.gender,
            "bio": user.bio
        }
    }


@router.put("/update")
async def update_user_info(
        update_data:UserUpdateRequest,
        authorization: str = Header(...),
        db: AsyncSession = Depends(get_db)
):
    """
    更新当前登录用户信息
    Args:
        update_data: 更新用户信息请求数据
        authorization: Authorization请求头
        db: 数据库会话
    Returns:
        UserUpdateResponse: 更新成功响应
    """
    try:
        token=authorization
        user=await users.get_user_by_token(db,token)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="无效的认证令牌或令牌已过期"
            )
        updated_user=await users.update_user(db,user.username,update_data)

        return {
            "code":200,
            "message":"更新成功",
            "data":{
                "id": updated_user.id,
                "username": updated_user.username,
                "nickname": updated_user.nickname,
                "avatar": updated_user.avatar,
                "gender": updated_user.gender,
                "bio": updated_user.bio
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="更新失败，请稍后重试"
        )

