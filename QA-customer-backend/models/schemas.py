"""
Pydantic 数据模型定义
定义请求和响应的数据结构
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ChatRequest(BaseModel):
    """聊天请求模型"""
    question: str = Field(..., min_length=1, max_length=2000, description="用户问题")
    session_id: str = Field(..., description="会话ID（必填，用于保持上下文）")
    user_id: Optional[str] = Field(None, description="用户ID")


class ChatResponse(BaseModel):
    """聊天响应模型"""
    answer: str = Field(..., description="AI 回复")
    session_id: str = Field(..., description="会话ID")


class HealthResponse(BaseModel):
    """健康检查响应模型"""
    status: str = Field(default="ok", description="服务状态")
    message: str = Field(default="智能客服服务运行中", description="状态消息")
    timestamp: datetime = Field(default_factory=datetime.now, description="时间戳")


class ErrorResponse(BaseModel):
    """错误响应模型"""
    error: str = Field(..., description="错误类型")
    message: str = Field(..., description="错误信息")
    detail: Optional[str] = Field(None, description="详细错误信息")


class ConversationRecord(BaseModel):
    """对话记录模型（用于数据库存储）"""
    id: Optional[int] = Field(None, description="记录ID")
    session_id: str = Field(..., description="会话ID")
    user_message: str = Field(..., description="用户消息")
    ai_response: str = Field(..., description="AI回复")
    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")
    model: str = Field(default="deepseek-chat", description="使用的模型")
    tokens_used: Optional[int] = Field(None, description="使用的 token 数量")


class CreateSessionResponse(BaseModel):
    """创建会话响应模型"""
    id: int = Field(..., description="数据库自增ID")
    session_id: str = Field(..., description="会话ID")
    user_id: str = Field(..., description="用户ID")


class SessionInfo(BaseModel):
    """会话信息模型"""
    id: int = Field(..., description="数据库自增ID")
    session_id: str = Field(..., description="会话ID")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")
    message_count: int = Field(..., description="消息数量")
