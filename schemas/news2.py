# import asyncio
# import time
# from fastapi import Request
# from starlette.responses import JSONResponse
# from collections import defaultdict
# from main import app
#
# ###性能中间件 性能监控与超时
# async def perfrommance_middleware(request:Request, call_next):
#     start_time=time.time()
#
#     try:
#         response=await  asyncio.wait_for(
#             call_next(request),
#             timeout=30.0
#         )
#     except asyncio.TimeoutError:
#         return JSONResponse(
#             status_code=504,
#             content={"error":"请求超时"}
#         )
#     process_time=time.time()-start_time
#
#     #记录警告
#     if process_time>0.5:
#
#         print(f"警告：请求处理时间过长，耗时为{process_time:.2f}秒")
#     response.headers["X-Process-Time"]=str(process_time)
#     return  response
#
# app.add_middleware(perfrommance_middleware)
#
# ## 请求头中间件
# async def headers_middleware(request:Request,call_next):
#     request.id=request.headers.get("X-Request-Id","generated-id")
#
#     request.state.request_id=request.id
#     response=await call_next(request)
#
#     response.headers["X-Request-Id"]=request.id # 添加请求ID 没获取到请求ID时，使用默认值（generated-id）
#     response.headers["Server"]="MyAPI"  # 添加服务器名称
#
#     return response
#
# app.add_middleware(headers_middleware)
#
#
#
# ## 限流
# # 简单的内存限流
# rate_limit_store = defaultdict(list)  # IP -> [timestamp1, timestamp2, ...]
#
# async def rate_limit_middleware(request: Request, call_next):
#     client_ip = request.client.host
#
#     # 清理旧记录
#     now = time.time()
#     rate_limit_store[client_ip] = [
#         t for t in rate_limit_store[client_ip]
#         if now - t < 60  # 1分钟内
#     ]
#
#     # 检查是否超限
#     if len(rate_limit_store[client_ip]) >= 100:  # 1分钟最多100次
#         return JSONResponse(
#             status_code=429,
#             content={"error": "请求过于频繁"}
#         )
#
#     # 记录本次请求
#     rate_limit_store[client_ip].append(now) # 添加当前时间戳
#     return await call_next(request) # 继续处理请求
#
# app.add_middleware(rate_limit_middleware)
#
# """
# 场景	中间件作用	    优先级
# 认证	拦截未登录请求	    ⭐⭐⭐⭐⭐
# 日志	记录所有请求	    ⭐⭐⭐⭐⭐
# CORS	处理跨域	    ⭐⭐⭐⭐⭐
# 限流	    防止滥用	    ⭐⭐⭐⭐
# 性能监控	记录响应时间	⭐⭐⭐⭐
# 统一格式	标准化输出	⭐⭐⭐
# 错误处理	避免暴露细节	⭐⭐⭐⭐
#
# """
# import  numpy
# import pandas as  pd
# df={
#     "场景":["认证","日志","CORS","限流","性能监控","统一格式","错误处理"],
#     "中间件作用":[
#         "拦截未登录请求",
#         "记录所有请求",
#         "处理跨域",
#         "防止滥用",
#         "记录响应时间",
#         "标准化输出",
#         "避免暴露细节"
#     ],
#     "优先级":["⭐⭐⭐⭐⭐","⭐⭐⭐⭐⭐","⭐⭐⭐⭐⭐","⭐⭐⭐⭐","⭐⭐⭐","⭐⭐","⭐"]
#
# }
# df = pd.DataFrame(df).set_index("场景")
# print(df)