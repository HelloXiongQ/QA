"""
路由层 - 健康检查
定义系统健康检查接口
"""
from fastapi import APIRouter
from models.schemas import HealthResponse


router = APIRouter(tags=["系统接口"])


@router.get("/", response_model=HealthResponse)
async def root():
    """健康检查接口"""
    return HealthResponse(
        status="ok",
        message="智能客服服务运行中"
    )


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """详细健康检查接口"""
    return HealthResponse(
        status="ok",
        message="所有服务正常运行"
    )
