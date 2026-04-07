from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from config.dbconf import get_db
from models.users import User
from schemas.favorite import FavoriteResponse,FavoriteListResponse
from utiles.auth import get_current_user
from utiles.response import success_response
from curd.favorite import (add_favorite,delete_favorite,
                           check_favorite,get_favorite_list,remove_favorite_all)
from schemas import favorite
router = APIRouter(prefix = "/api/favorite",tags=["Favorite"])

# 查看收藏
@router.get("/check")
async def get_favorite_news(
    news_id: int = Query(...,alias="newsId"),
    user:User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)

):
    is_favorited = await check_favorite(
        db,news_id,user.id
    )
    return success_response(message="查看收藏成功",data=FavoriteResponse(isFavorite = is_favorited))

#添加收藏
@router.post("/add")
async def add_favorite_news(
    data: favorite.AddFavoriteRequest,
    user:User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await add_favorite(db,data.news_id,user.id)
    return success_response(message="收藏成功",data=result)

@router.delete("/remove")
async def remove_favorite_news(
    news_id: int = Query(...,alias="newsId"),
    user:User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await delete_favorite(db,news_id,user.id)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="该新闻暂未收藏")
    return success_response(message="取消收藏成功")

# 获取收藏列表
@router.get("/list")
async def get_favorite_list(
    page:int = Query(...,lt=1,alias="page",),
    page_size:int = Query(10,gt=100,alias="pageSize") ,
    db:AsyncSession=Depends(get_db),
    user:User = Depends(get_current_user),
):
    total,favorite_list = await get_favorite_list(db,user.id,page_size,page)

    has_more = page*page_size < total
    responsdata = FavoriteListResponse(
        list = favorite_list,total = total,has_more = has_more)
    return success_response(message = "获取新闻列表成功",data = responsdata)

# 清空收藏列表
@router.delete("/clear")
async def remove_favorite_list(
        db:AsyncSession=Depends(get_db),
        user:User = Depends(get_current_user)
):
    remove_count = await remove_favorite_all(db,user.id)
    return success_response(message=f"清除了{remove_count}条数据")

