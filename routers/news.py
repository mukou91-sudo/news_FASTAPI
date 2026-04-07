from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy import null
from sqlalchemy.ext.asyncio import AsyncSession


from config.dbconf import get_db
from curd.news import (get_category,get_news_list,get_news_count,
                       get_news_detail,increase_news_views,get_related_news)
# 总体方法
# 1.创建模板路由 2.创建基类和模型类 3.完成增删改查函数 4.在路由中调用
# 前提是完成了连接数据库的配置文件有了对话工厂
# 创建实例
# prefix 路径 tags 文档标识
router = APIRouter(prefix="/api/news", tags=["news"])

@router.get("/categories")
async def get_categories(db: AsyncSession = Depends(get_db), skip: int = 0, limit: int = 100):
    categories = await get_category(db, skip, limit)
    return {
        "code": 200,
        "message": "获取新闻分类成功",
        "data": categories
    }

@router.get("/list")
async def get_news(
        db: AsyncSession = Depends(get_db),
        category_id: int = Query(..., alias="categoryId", lt=100),
        page: int = 1,
        page_size: int = Query(10, alias="pageSize", lt=100),
        ):
    skip = (page - 1) * page_size
    new_list = await get_news_list(db, category_id, skip, page_size)
    total = await get_news_count(db, category_id)
    has_more = (skip + page_size) < total
    return{
        "code": 200,
        "message": "success",
        "data": {
            "list": new_list,
            "total": total,
            "hasMore": has_more,
        }
    }

@router.get("/detail")
async def get_detail(
        db: AsyncSession = Depends(get_db),
        news_id: int = Query(..., alias="id"),
):
    news_detail = await get_news_detail(db, news_id)
    if not news_detail:
        raise HTTPException(status_code="404",detail="所查找新闻不存在")

    rowcount = await increase_news_views(db,news_id)
    if not rowcount:
        raise HTTPException(status_code="404",detail="更新浏览量失败")

    related_news = await get_related_news(db,news_detail.id,news_detail.category_id)
    return{
            "code": 200,
            "message": "success",
            "data": {
                "id": news_detail.id,
                "title": news_detail.title,
                "content": news_detail.content,
                "image": news_detail.image,
                "author":news_detail.author,
                "publishTime": news_detail.publish_time,
                "categoryId": news_detail.category_id,
                "views": news_detail.views,
                "relatedNews": related_news
            }
    }