from datetime import datetime

from sqlalchemy import func, select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from models.history import History
from models.news import News


# 增加浏览历史
async def add_history(
    db:AsyncSession,
    user_id:int,
    news_id:int

):

    # 先查询是否有浏览历史
    query = select(History).where(History.news_id == news_id,History.user_id == user_id)
    result = await db.execute(query)
    existing_history = result.scalar_one_or_none()

    if existing_history:
        existing_history.view_time = datetime.now()
        await db.commit()
        await db.refresh(existing_history)
        return existing_history
    else:
        history = History(user_id = user_id,news_id=news_id)
        db.add(history)
        await db.commit()
        await db.refresh(history)
        return history

# 获取浏览历史列表
async def get_history_list(
        db:AsyncSession,
        user_id:int,
        page:int,
        page_size:int
):
    count_stmt = select(func.count(History.id)).where(History.user_id == user_id)
    count_result = await db.execute(count_stmt)
    total = count_result.scalar_one_or_none()

    skip = (page-1)*page_size
    list_stmt = (select(News,History.view_time.label("view_time"),History.id.label("history.id"))
                 .join(History,History.news_id ==News.id)
                 .where(History.user_id == user_id)
                 .order_by(History.view_time.desc())
                 .offset(skip).limit(page_size))

    list_result =await db.execute(list_stmt)
    history_list = list_result.all() #sclars().all()

    return total,history_list

# 删除单条历史记录
async def delete_history_new(
        db:AsyncSession,
        user_id:int,
        news_id:int
):
    stmt = delete(History).where(History.news_id == news_id,History.user_id==user_id)
    result = await db.execute(stmt)
    await db.commit()

    return result.rowcount > 0

#删除全部历史
async def clear_history_news(
        db:AsyncSession,
        user_id:int,
):
    stmt = delete(History).where(History.user_id == user_id)
    result = await db.execute(stmt)
    await db.commit()

    return result.rowcount >0