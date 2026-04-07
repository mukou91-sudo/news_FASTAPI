from http.client import HTTPException

from anyio import get_current_task
from fastapi.openapi.utils import status_code_ranges
from fastapi.params import Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status
from curd import users
from config.dbconf import get_db
from fastapi import HTTPException
from sqlalchemy import Select, alias  # 添加 Select

from datetime import datetime  # 需要添加
async def get_current_user(
    authorization: str = Header(...,alias="Authorization"),
    db:AsyncSession = Depends(get_db)
):
    token = authorization.replace("Bearer","")
    user = await users.get_user_by_token(db,token)

    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="无效的令牌或者令牌已过期")

    return user
# async def get_current_user(
#         authorization: str = Header(..., alias="Authorization"),
#         db: AsyncSession = Depends(get_db)
# ):
#     # Bearer xxxxx
#     # token = authorization.split(" ")[1]
#     token = authorization.replace("Bearer ", "")
#     user = await users.get_user_by_token(db, token)
#     if not user:
#         raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="无效的令牌或已经过期的令牌")
#
#     return user