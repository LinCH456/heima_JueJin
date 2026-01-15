from datetime import  datetime
from typing import  Optional
from pydantic import  BaseModel,Field,ConfigDict


class NewsInfo(BaseModel):
    """
    新闻信息模型
    """
    id:int = Field(None,title="新闻ID")
    title:str = Field(...,title="新闻标题")
    category_id:int = Field(...,title="新闻分类ID")
    views:int = Field(0,title="新闻浏览量")
    publish_time:datetime = Field(datetime.now(),title="新闻发布时间")
    description:Optional[str] = Field(None,title="新闻简介")
    image:Optional[str] = Field(None,title="新闻图片")
    author:Optional[str] = Field(None,title="新闻作者")


    model_config = ConfigDict(
        from_attributes=True,# 将模型字段映射到数据库字段
        arbitrary_types_allowed=True,# 允许任意类型
        populate_by_name=True,# 根据字段名称填充数据

                              )
