from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder

def success_response(message: str="success",data=None ):
    content = {
        "code":200,
        "message":message,
        "data":data
    }

    #把任何的FASTAPI Pydantic ORM对象都要正常响应 ->code message data
    ## 把 Pydantic / ORM / datetime 转成 JSON 可序列化格式 jsonable_encoder
    return JSONResponse(content = jsonable_encoder(content))