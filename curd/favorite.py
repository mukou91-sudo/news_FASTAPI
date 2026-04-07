from sqlalchemy import select, delete, func, join
from sqlalchemy.ext.asyncio import AsyncSession

from models.favorite import Favorite
from models.news import News



async def check_favorite(
    db:AsyncSession,
    news_id:int,
    user_id:int
):
    query = select(Favorite).where(Favorite.user_id == user_id,Favorite.news_id==news_id)
    result = await db.execute(query)
    return result.scalar_one_or_none() is not None


async def add_favorite(
    db:AsyncSession,
    news_id:int,
    user_id:int
):
    favorite = Favorite(user_id = user_id,news_id=news_id)
    db.add(favorite)
    await db.commit()
    await db.refresh(favorite)
    return  favorite

async def delete_favorite(
    db:AsyncSession,
    news_id:int,
    user_id:int
):
    # 放置数据库执行的语句都要用stmt变量名字
    stmt = delete(Favorite).where(Favorite.news_id == news_id,
                                  Favorite.user_id == user_id)
    result = await db.execute(stmt)
    await db.commit()

    return result.rowcount > 0

# 需要连表查询News和Favorite，同名字段要处理，要查出新闻列表，是否需要更多（判断在路由就可完成）
# total总量 fuc.count 别名 Favorite.create_at.label("favorite_time")
async def get_favorite_list(
        db:AsyncSession,
        user_id:int,
        pase_size:int,
        page:int,

):
    count_stmt = select(func.count()).where(Favorite.news_id == News.id,Favorite.user_id==user_id)
    count_result = await db.execute(count_stmt)
    total = count_result.scalar_one_or_none()

    skip = (page-1)*pase_size
    #联合表查新闻列表
    #语法select( 查询的主体模型类, 字段重命名 ).join( join 的模型类, join 的条件)
    favorite_stmt = (select(News,Favorite.created_at.label("favorite_time"),
           Favorite.id.label("favorite_id")).join(Favorite,Favorite.news_id == News.id)
    .where(
        Favorite.user_id == user_id
    ).order_by(Favorite.created_at.desc(),).offset(skip).limit(pase_size))
    favorite_result = await db.execute(favorite_stmt)
    favorite_news_list = favorite_result.scalars().all()

    return total, favorite_news_list

#删除收藏列表
async def remove_favorite_all(
    db:AsyncSession,
    user_id:int
):
    stmt = delete(Favorite).where(Favorite.user_id == user_id)
    result = await db.execute(stmt)
    await db.commit()

    return result.rowcount or 0