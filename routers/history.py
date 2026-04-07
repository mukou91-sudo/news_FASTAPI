from http.client import HTTPException

from fastapi import APIRouter
from fastapi.params import Depends, Query
from sqlalchemy.dialects.postgresql import hstore
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from config.dbconf import get_db
from models.users import User
from utiles.auth import get_current_user
from utiles.response import success_response
from curd.history import add_history,get_history_list,delete_history_new,clear_history_news
from schemas.history import AddHistoryRequest, HistoryListResponse, HistoryNewsItemResponse

router = APIRouter(prefix = "/api/history",tags=["history"])

@router.post("/add")
async def add_new_history(
        data:AddHistoryRequest,
        db:AsyncSession = Depends(get_db),
        user : User =Depends(get_current_user)
):
    result = await add_history(db, user.id, data.news_id)

    return success_response(message="添加成功", data = result)

#获取浏览历史列表
@router.get("/list")
async def get_news_history_list(
        page: int = Query(1,ge=1),
        page_size: int = Query(10,alias="pageSize",ge=1,le=100),
        user:User = Depends(get_current_user),
        db:AsyncSession =Depends(get_db)
):
    total,history_list = await get_history_list(db,user.id,page,page_size)
    has_more = page*page_size < total

    list = [HistoryNewsItemResponse.model_validate({
        **news.__dict__,
        "view_time": view_time,
        "history_id": history_id
    }) for news, view_time, history_id in history_list]
    responsedata = HistoryListResponse(
        list=list,
        total=total,
        has_more = has_more
    )
    return success_response(message="success",data = responsedata)

@router.delete("/delete/{history_id}")
async def delete_history(
        history_id: int,
        user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),

):
    result = await delete_history_new(db,user.id,history_id)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="该新闻暂未记录")
    return success_response(message="删除成功")

@router.delete("/clear")
async def clear_history(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await clear_history_news(db,user.id)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="清空失败")
    return success_response(message="清空成功")