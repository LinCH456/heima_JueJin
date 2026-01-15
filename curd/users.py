from sqlalchemy import update
from sqlalchemy.ext.asyncio import  AsyncSession
from sqlalchemy.future import select
from passlib.context import CryptContext
import uuid
from datetime import  datetime,timedelta

from models.users import User,UserToken
from schemas.users import UserRegisterRequest


#密码加密上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_password_hash(password:str) ->str:
    """
    Args:
        password:铭文密码

    :return:
        str:哈希后的密码
    """

    return pwd_context.hash(password)
async def get_user_by_username(db:AsyncSession,username:str) ->User:
    """根据用户名获取用户"""
    """
    Args:
        db:数据库连接
        username:用户名

    :return:
        User:用户对象,不存在则返回None
        
    """
    query=select(User).where(User.username==username)
    result=await db.execute(query)
    return result.scalar_one_or_none()

async def create_user(db:AsyncSession,user_data:UserRegisterRequest) ->User:
    """创建用户

    Args:
        db:数据库会话
        user_data:用户注册数据
    :return:
        User:创建的用户对象
    """
    #对密码进行哈希处理
    hashed_password=get_password_hash(user_data.password)

    #创建用户对象
    db_user=User(
        username=user_data.username,
        password=hashed_password

    )
    ## db.add(User(**user_data.model_dump())) --> 这种方法有安全风险：直接使用明文密码，未经过哈希处理

    #添加进数据库
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)

    return db_user



async def create_user_token(db:AsyncSession,user_id:int) ->str:
    """创建用户令牌

    Args:
        db:数据库会话
        user_id:用户对象ID

    :return:
        UserToken:创建的用户令牌对象
    """
    #创建令牌对象
    token=str(uuid.uuid4()) #生成一个随机的、唯一的字符串
    #设置过期时间(7天)
    expires_at=datetime.now()+timedelta(days=7)

    #查询用户是否已有令牌记录
    query=select(UserToken).where(UserToken.user_id==user_id)
    result=await db.execute(query)
    existing_token=result.scalar_one_or_none()
    if existing_token:
        #如果用户已令牌，则更新令牌信息
        existing_token.token=token
        existing_token.expires_at=expires_at
        await db.commit()

    else:
        #如果没有令牌，则创建新的令牌对象
        db_token=UserToken(
            user_id=user_id,
            token=token,
            expires_at=expires_at
        )
        db.add(db_token)
        await db.commit()
        await db.refresh(db_token)
    return token


def verify_password(plain_password:str,hashed_passowrd:str) ->bool:
    """
    Args:
        plain_password:明文密码，从客户端获取
        hash_password:哈希密码

    :return:
        bool:验证密码是否正确
    """
    return pwd_context.verify(plain_password,hashed_passowrd)

async def authenticate_user(db:AsyncSession,username:str,password:str)->User:
    """

    :param db:  数据库会话
    :param username: 用户名
    :param password: 密码
    :return:
        User:验证成功的用户对象，验证失败返回None

    """
    user=await get_user_by_username(db,username)
    if not user:
        return  None
    if not verify_password(password,user.password):
        return None
    return user


async def get_user_by_token(db:AsyncSession,token:str) ->User:
    """
    根据令牌获取用户


    Args：
        db:数据库会话
        tokne:访问令牌
    :return
        User:用户对象，如果令牌无效或者过期返回None
    """
    #查询令牌
    query = select(UserToken).where(UserToken.token == token)
    result = await db.execute(query)
    db_token = result.scalar_one_or_none()

    #检查令牌是否存在且未过期
    if not db_token or db_token.expires_at < datetime.now():
        return None
    #查询用户
    query = select(User).where(User.id == db_token.user_id)
    result = await db.execute(query)
    return result.scalar_one_or_none()



async def update_user(db:AsyncSession,username:str,user_data:UserRegisterRequest)->User:
    """
    更新用户信息

    Args:
        db:数据库会话
        username:用户名
        user_data:更新用户数据

    :return:
        User:更新后的用户对象
    """
    """
        方法1:
            users_bname=await db.get(User,username)
            if not  users_bname:
                raise HTTPException(
            status_code=status.HTTP_404_INTERNAL_SERVER_ERROR,
            detail="查询不到该用户信息"
             )
             stmt = update(User).where(User.username == username).values(**user_data.model_dump(exclude_unset=True,exclude_defaults=True))
     """
    try:
        # 构建更新字典，只包含非空字段，可根据实际字段需要修改
        update_data = {}
        if user_data.nickname is not None:
            update_data["nickname"] = user_data.nickname
        if user_data.avatar is not None:
            update_data["avatar"] = user_data.avatar
        if user_data.gender is not None:
            update_data["gender"] = user_data.gender
        if user_data.bio is not None:
            update_data["bio"] = user_data.bio
        if user_data.phone is not None:
            update_data["phone"] = user_data.phone

        #如果有更新的字段，则执行更新操作
        if update_data:
            stmt = update(User).where(User.username == username).values(**update_data)
            await db.execute(stmt)
            await db.commit()

        #查询更新后的用户对象
        updated_user = await get_user_by_username(db, username)
        return updated_user
    except Exception as e:
        #处理异常
        await db.rollback()
        raise e
