"""
智能客服后端服务入口
使用 FastAPI + Agno Agent + DeepSeek 国产大模型
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn

from config import settings
from agents import create_manufacturing_agent


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    print("🚀 智能客服服务启动中...")
    print(f"📊 模型: DeepSeek ({settings.DEEPSEEK_MODEL})")
    print(f"📁 数据目录: {settings.DATA_DIR}")
    
    # 初始化用户数据库
    from database.connection import db_manager
    db_manager  # 触发用户数据库初始化，创建表结构
    print("✅ 用户数据库初始化完成")
    
    # 初始化 Agno 数据库（AI 上下文专用）
    print(f"📁 Agno 数据库路径: {settings.AGNO_DB_PATH}")
    
    # 创建 Agent 实例以初始化 Agno 数据库表结构
    agent = create_manufacturing_agent()
    
    # 初始化表结构（Agno 会在首次运行时自动创建，这里只是确保目录存在）
    print("✅ Agno 数据库初始化完成")
    
    print("✅ 服务已就绪")
    
    yield
    print("👋 智能客服服务正在关闭...")


# 创建 FastAPI 应用
app = FastAPI(
    title="制造业智能客服 API",
    description="""
    基于 Agno Agent + DeepSeek 的智能客服系统后端 API

    ## 功能特点
    - 🤖 AI 智能问答（制造业场景）
    - 💬 多会话支持
    - 📝 对话历史记录
    - 🔗 上下文关联
    - 📦 支持 JSON 结构化输出
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
from routers import chat, health
app.include_router(health.router)
app.include_router(chat.router)


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=settings.PORT,
        reload=True,
        log_level="info"
    )