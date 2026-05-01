"""
路由层 - 聊天接口
定义聊天相关的 API 端点（流式输出）
"""
from fastapi import APIRouter, Query, HTTPException, Depends
from fastapi.responses import StreamingResponse

from models.schemas import ChatRequest
from services.chat_service import ChatService, get_chat_service

router = APIRouter(prefix="/api", tags=["聊天接口"])


# ==================== 依赖注入 ====================

def get_service() -> ChatService:
    """依赖注入：获取 ChatService 实例"""
    return get_chat_service()


# ==================== 会话管理接口 ====================

@router.get("/session/{id}")
async def get_session_id_by_id(id: int, service: ChatService = Depends(get_service)):
    """
    通过数据库自增id获取session_id（无则创建）

    - **id**: 数据库自增主键
    """
    try:
        return service.get_or_create_session_by_id(id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sessions")
async def list_sessions(limit: int = Query(default=100, ge=1, le=500), service: ChatService = Depends(get_service)):
    """
    获取所有会话列表（供前端选择）

    - **limit**: 返回数量限制（默认100，最大500）
    """
    try:
        sessions = service.list_sessions(limit)
        return {"count": len(sessions), "sessions": sessions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/session/info/{session_id}")
async def get_session(session_id: str, service: ChatService = Depends(get_service)):
    """
    获取会话信息

    - **session_id**: 会话ID
    """
    try:
        info = service.get_session_info(session_id)
        if not info:
            raise HTTPException(status_code=404, detail="未找到该会话")
        return info
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/session/{session_id}")
async def delete_session(session_id: str, service: ChatService = Depends(get_service)):
    """
    删除会话（完全删除会话及其所有对话记录）

    - **session_id**: 会话ID
    """
    try:
        success = service.clear_session(session_id)
        if not success:
            raise HTTPException(status_code=404, detail="未找到该会话")
        return {"message": "会话已删除", "session_id": session_id}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/clear/{session_id}")
async def clear_conversation(session_id: str, service: ChatService = Depends(get_service)):
    """
    清空对话（保留会话，删除对话记录）
    同时清理 customer_service.db 和 agno_cache.db 中对应 session_id 的数据

    - **session_id**: 会话ID
    """
    try:
        service.clear_conversation(session_id)
        return {"message": "对话已清空", "session_id": session_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== 聊天接口 ====================

@router.post("/chat/stream", response_class=StreamingResponse)
async def chat_stream(request: ChatRequest, service: ChatService = Depends(get_service)):
    """
    智能客服聊天接口 - 流式输出

    - **question**: 用户问题（必填，1-2000字符）
    - **session_id**: 会话ID（必填，用于保持上下文）
    - **user_id**: 用户ID（可选，用于 AI 查询用户订单时识别身份）
    """
    return StreamingResponse(
        service.stream_chat(
            request.question,
            request.session_id,
            user_id=request.user_id
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Session-Id": request.session_id,
        }
    )


@router.get("/history/{session_id}")
async def get_history(session_id: str, limit: int = Query(default=20, ge=1, le=100), service: ChatService = Depends(get_service)):
    """
    获取对话历史

    - **session_id**: 会话ID
    - **limit**: 返回记录数量（默认20，最大100）
    """
    try:
        history = service.get_history(session_id, limit)
        return {"session_id": session_id, "count": len(history), "history": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== 调试接口 ====================

@router.get("/debug/orders")
async def debug_orders(service: ChatService = Depends(get_service)):
    """
    调试接口：查看所有订单数据
    """
    try:
        orders = service.get_all_orders(100)
        return {"count": len(orders), "orders": orders}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/debug/session/{session_id}")
async def debug_session(session_id: str, service: ChatService = Depends(get_service)):
    """
    调试接口：查看 session 的详细信息（包括 user_id）
    """
    try:
        db = service.db
        info = db.get_session_info(session_id)
        if info:
            user_id = db.get_session_user_id(session_id)
            info["db_user_id"] = user_id
            # 尝试获取订单
            if user_id:
                info["orders"] = db.get_orders_by_user(user_id)
        return info or {"error": "session not found"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
