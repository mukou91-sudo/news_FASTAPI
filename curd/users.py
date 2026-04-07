import hashlib
import uuid
from datetime import datetime, timedelta
from http.client import HTTPException
from tkinter.tix import Select

from pydantic_core.core_schema import none_schema
from sqlalchemy import select, func, Update, result_tuple, update
from sqlalchemy.ext.asyncio import AsyncSession
from models.users import User,UserToken
from schemas.users import UserRequest, UserUpdateRequest
from utiles import security


#根据用户查询数据库
async def get_users_by_username(db: AsyncSession,username:str):
    query = select(User).where(User.username == username)
    result = await db.execute(query)
    return result.scalar_one_or_none()

async def create_user(db:AsyncSession,user_data:UserRequest):
    # 密码加密处理
    hashed_password = security.get_hashed_password(user_data.password)
    user = User(username=user_data.username,password=hashed_password)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user

async def create_token(db:AsyncSession,user_id: int):
    token = str(uuid.uuid4())
    expires_at = datetime.now() + timedelta(days=7)
    query = select(UserToken).where(UserToken.user_id == user_id)
    result = await db.execute(query)
    user_token = result.scalar_one_or_none()

    if(user_token):
        user_token.token = token
        user_token.expires_at = expires_at
    else:
        user_token = UserToken(user_id=user_id,token=token,expires_at=expires_at)
        db.add(user_token)
        await db.commit()
        await db.refresh(user_token)

    return token

# 登录验证用户是否存在，密码是否正确
async def authenticate_user(db:AsyncSession,username:str,password:str):
    exist_user = await get_users_by_username(db,username)
    if not exist_user:
        return None
    if not security.verify_password(password, exist_user.password):
        return None
    return exist_user

# 根据token查看用户信息
async def get_user_by_token(db:AsyncSession,token:str):
    query = select(UserToken).where(UserToken.token == token)
    result = await db.execute(query)
    db_token = result.scalar_one_or_none()

    if not db_token or db_token.expires_at < datetime.now():
        return None

    query = select(User).where(User.id == db_token.user_id)
    result = await db.execute(query)
    return result.scalar_one_or_none()

# 修改用户信息
async def update_user_info(db:AsyncSession,username:str,user_data:UserUpdateRequest):
    query = update(User).where(User.username == username).values(**user_data.model_dump(
        exclude_unset = True,
        exclude_none = True
    ))
    result = await db.execute(query)
    await db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404,detail="用户不存在")

    #获取更新后的用户
    updated_user = await get_users_by_username(db,username)
    return updated_user

#修改账户密码
# 检查用户是否登录（注册路由已经做了）->检查密码是否和存储密码一致->更新密码
async def update_user_password(db:AsyncSession,user:User,old_passwprd:str,new_password:str):
    if not security.verify_password(old_passwprd,user.password):
        return False
    hashed_new_pwd = security.get_hashed_password(new_password)
    user.password = hashed_new_pwd
    # 由SQLAlchemy来掌管user对象，确保在session过期关闭的情况下可以提交。
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return True

