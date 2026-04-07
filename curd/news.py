from fastapi.encoders import jsonable_encoder
from sqlalchemy import select, func, Update
from sqlalchemy.ext.asyncio import AsyncSession

from cache.news import get_cached_categories, set_cache_categories,get_cache_news_list,set_cache_news_list
from models.news import Category, News
from fastapi.encoders import jsonable_encoder

from schemas.base import NewsItemBase


async def get_category(db:AsyncSession,skip:int=0,limit:int = 100):
    # 先尝试从缓存中获取数据
    cached_categories = await get_cached_categories()
    if cached_categories:
        return cached_categories

    stmt = select(Category).offset(skip).limit(limit)
    result = await db.execute(stmt)
    categories =  result.scalars().all()

    # 写入缓存
    if categories:
        categories = jsonable_encoder(categories)
        await set_cache_categories(categories)

    return categories

async def get_news_list(db:AsyncSession,category_id:int,skip:int=0,limit:int = 100):
    page = int(skip/limit) + 1 # //取证
    cached_new_list = await get_cache_news_list(category_id,page,limit)
    if cached_new_list:
        # 缓存得到的是字符串必须转化为orm对象
        return [News(**item) for item in cached_new_list]

    stmt = select(News).where(News.category_id == category_id).offset(skip).limit(limit)
    result = await db.execute(stmt)
    news_list =  result.scalars().all()
    if news_list:
        # 先把 ORM 数据 转换 字典才能写入缓存
        # ORM 转成 Pydantic，再转为 字典,,model_dump转字典
        # by_alias=False 不适用别名，保存 Python 风格，因为 Redis 数据是给后端用的
        # SQLAlchemy 对象或字典 → Pydantic 模型（校验+转换）
        news_data = [NewsItemBase.model_validate(item).model_dump(mode="json", by_alias=False) for item in news_list]
        await set_cache_news_list(category_id,page,limit,news_data)
    return  news_list

async def get_news_count(db:AsyncSession,category_id:int):
    stmt = select(func.count(News.id)).where(News.category_id == category_id)
    result = await db.execute(stmt)
    return result.scalar_one()  # 就返回的单一的计算数值

async def get_news_detail(db:AsyncSession,news_id:int):
    stmt = select(News).where(News.id == news_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

async def increase_news_views(db:AsyncSession,news_id:int):
    stmt = Update(News).where(News.id == news_id).values(views=News.views+1)
    result = await db.execute(stmt)
    await db.commit()

    return result.rowcount > 0  # rowcount 是 SQL 执行结果对象的属性，表示受影响的行数

async def get_related_news(db:AsyncSession,news_id:int,category_id:int,limit:int = 5):
    stmt = select(News).where(
        News.category_id == category_id,
        News.id != news_id,

    ).order_by(
        News.views.desc(),
        News.publish_time.desc()
    ).limit(limit)
    result = await db.execute(stmt)
    related_news = result.scalars().all()
    # return related_news
    return [{

            "id": news_detail.id,
            "title": news_detail.title,
            "content": news_detail.content,
            "image": news_detail.image,
            "author":news_detail.author,
            "publishTime": news_detail.publish_time,
            "categoryId": news_detail.category_id,
            "views": news_detail.views}
         for news_detail in related_news]