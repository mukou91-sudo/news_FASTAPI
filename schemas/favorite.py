from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy import alias

from schemas.base import NewsItemBase


class FavoriteResponse(BaseModel):
    is_favorite:bool = Field(...,alias ="isFavorite",description="是否收藏")


class AddFavoriteRequest(BaseModel):
    news_id:int = Field(...,alias="newsId",description="收藏新闻Id")

class RemoveFavoriteRequest(BaseModel):
    news_id:int = Field(...,alias="newsId",description="删除收藏新闻Id")

# 规划两个类： 一个是新闻模型类 + 收藏的模型类
class FavoriteNewsItemResponse(NewsItemBase):
    favorite_id: int = Field(alias="favoriteId")
    favorite_time: datetime = Field(alias="favoriteTime")

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True
    )


# 收藏列表接口响应模型类
class FavoriteListResponse(BaseModel):
    list: list[FavoriteNewsItemResponse]
    total: int
    has_more: bool = Field(alias="hasMore")

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True
    )