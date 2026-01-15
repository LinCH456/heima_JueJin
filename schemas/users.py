from pydantic import BaseModel

class UserRegisterRequest(BaseModel):
    """
    用户注册请求数据模型
    """
    username: str  # 用户名，必填
    password: str  # 密码，必填

    model_config = {
            "json_schema_extra": {
                "examples": {
                    "username": "example_user",
                    "password": "example_password"
                }
            }
        }

class UserLoginRequest(BaseModel):
    """
    用户登录请求数据模型
    """
    username:str  # 用户名，必填
    password:str   # 密码，必填
    model_config = {
        "json_schema_extra": {
            "examples": {
                "username": "example_user",
                "password": "example_password"
            }
        }
    }

class UserUpdateRequest(BaseModel):
    """
    用户信息更新请求数据模型
    """
    nickname: str = None
    avatar: str = None
    gender: str = None
    bio: str = None
    phone: str = None
    model_config = {
        "json_schema_extra": {
            "examples": {
                    "nickname": "New Nickname",
                    "avatar": "https://example.com/new_avatar.jpg",
                    "gender": "female",
                    "bio": "Updated bio"
            }
        }
     }