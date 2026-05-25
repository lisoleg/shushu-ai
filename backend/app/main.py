"""FastAPI应用入口。"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import chart, fly, proof, school

app = FastAPI(
    title=settings.app_name,
    version=settings.version,
    description=settings.description,
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(chart.router, prefix=settings.api_prefix)
app.include_router(fly.router, prefix=settings.api_prefix)
app.include_router(proof.router, prefix=settings.api_prefix)
app.include_router(school.router, prefix=settings.api_prefix)


@app.get("/")
async def root() -> dict:
    """健康检查端点。"""
    return {
        "name": settings.app_name,
        "version": settings.version,
        "status": "running",
    }


@app.get("/health")
async def health() -> dict:
    """健康检查。"""
    return {"status": "ok"}
