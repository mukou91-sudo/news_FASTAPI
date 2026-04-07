from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from config.dbconf import get_db
from models.users import User,UserToken
from schemas.users import UserRequest, UserInfoResponse, UserAuthResponse, UserUpdateRequest, UpdateUserPassword
from curd.users import get_users_by_username, create_user, create_token, authenticate_user, update_user_info, \
    update_user_password
from utiles.auth import get_current_user
from utiles.response import success_response

router = APIRouter(prefix="/api/user", tags=["users"])

@router.post("/register")
async def register(user_data: UserRequest, db: AsyncSession = Depends(get_db)):
    existing_user = await get_users_by_username(db,user_data.username)
    if existing_user:
      raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="用户已经存在")
    user = await create_user(db, user_data)

    token = await create_token(db,user.id)
#     return{
#       "code": 200,
#       "message": "注册成功",
#       "data": {
#         "token": token,
#         "userInfo": {
#           "id": user.id,
#           "username": user.username,
#           "bio": user.bio,
#           "avatar": user.avatar
#         }
#       }
# }
    # 把数据库对象ORM转换成 Pydantic 模型  UserInfoResponse.model_validate
    response_data = UserAuthResponse(token = token,user_info=UserAuthResponse.model_validate(user))
    return success_response(message="注册成功",data = response_data)

# 登录
@router.post('/login')
async def login(user_data: UserRequest, db: AsyncSession = Depends(get_db)):
    # 验证账户 密码，生成token
    user = await authenticate_user(db,user_data.username,user_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="账户或者密码错误")
    token = await create_token(db,user.id)
    response_data = UserAuthResponse(token=token, user_info=UserInfoResponse.model_validate(user))
    return success_response(message="登陆成功",data = response_data)

# 获取用户信息
@router.get("/info")
async def get_user_information(user:User = Depends(get_current_user)):
    return success_response(message="查看用户信息成功",data = UserInfoResponse.model_validate(user))
# # 查Token查用户 → 封装crud → 功能整合成一个工具函数 → 路由导入使用: 依赖注入

# 修改用户信息
@router.put("/update")
async def update_user_imformation(
    user_data:UserUpdateRequest,
    user:User = Depends(get_current_user),
    db:AsyncSession=Depends(get_db)
):
    user = await update_user_info(db,user.username,user_data)
    return success_response(message="修改用户信息成功",data = UserInfoResponse.model_validate(user))

# 修改账户密码
@router.put("/password")
async def update_user_pwd(
    pwd_data:UpdateUserPassword,
    user:User = Depends(get_current_user),
    db:AsyncSession=Depends(get_db)
):
    change_password = await update_user_password(db,user,pwd_data.old_password,pwd_data.new_password)
    if not change_password:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail="修改账户密码失败")
    return success_response(message="修改账户密码成功")