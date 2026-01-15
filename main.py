from fastapi import FastAPI
from routers import news,users,favorite

app = FastAPI()


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}


# 注册分类路由

app.include_router(news.router)
app.include_router(users.router)
app.include_router(favorite.router)