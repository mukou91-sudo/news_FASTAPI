import redis
import redis.asyncio as redia # 用于序列化 SQLAlchemy 对象
from typing import Any  # 标准类型
import json  # Python 标准库 json
REDIS_HOST = "localhost"
REDIS_PORT = 6379
REDIS_DB = 0
# 创建redis连接对象
redis_client = redia.Redis(
    host=REDIS_HOST, #Redis服务器地址
    port=REDIS_PORT, #Redis端口号
    db=REDIS_DB, #数据库编号：0-15
    decode_responses=True #将字节数据解码为字符串

)

async def get_cache(key:str):
    try:
        return await redis_client.get(key)
    except Exception as e:
        print(f"获取缓存失败：{e}")
        return None

#列表或者字典
async def get_json_cache(key: str):
    try:
        data = await redis_client.get(key)
        if data:
            return json.loads(data)
        return None
    except Exception as e:
        print(f"获取JSON缓存失败：{e}")
        return None

async def set_cache(key:str,value:Any,expire: int = 3600):
    try:
        if isinstance(value,(dict,list)):
            value = json.dumps(value, ensure_ascii=False) #中文不转意
        await redis_client.setex(key,expire,value)
        return True
    except Exception as e:
        print(f"设置JSON缓存失败：{e}")
        return None