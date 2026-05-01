"""
服务层 - 业务逻辑处理
处理聊天相关的业务逻辑（流式输出）
"""
import json
from typing import Optional, Dict, List, AsyncGenerator
from agents import get_manufacturing_agent
from agents.tools import set_current_session_id
from database.connection import get_db
from utils.history_summarizer import get_history_summarizer, MAX_MESSAGES_BEFORE_SUMMARY


class ChatService:
    """聊天服务类，处理业务逻辑"""

    def __init__(self):
        self.db = get_db()
        self._agent = None
        self._summarizer = None

    @property
    def agent(self):
        """获取 Agent 实例"""
        if self._agent is None:
            self._agent = get_manufacturing_agent()
        return self._agent

    @property
    def summarizer(self):
        """获取摘要器实例"""
        if self._summarizer is None:
            self._summarizer = get_history_summarizer()
        return self._summarizer

    def _check_and_summarize(self, session_id: str) -> bool:
        """
        检查是否需要摘要并执行

        Args:
            session_id: 会话ID

        Returns:
            是否执行了摘要
        """
        try:
            # 直接用 SQL 统计 is_summary=0 的记录数量
            count = self.db.count_non_summary_conversations(session_id)
            
            # 没超过阈值，不摘要
            if count <= MAX_MESSAGES_BEFORE_SUMMARY:
                return False
            
            print(f"📝 检测到 {count} 条未摘要记录，开始压缩历史...")
            
            # 获取需要摘要的记录
            history = self.db.get_all_conversations(session_id)
            non_summary_items = [item for item in history if not item.get("is_summary")]
            
            if not non_summary_items:
                return False
            
            # 转换为摘要器需要的格式
            messages = []
            for item in non_summary_items:
                messages.append({
                    "role": "user",
                    "content": item.get("user_message", "")
                })
                messages.append({
                    "role": "assistant",
                    "content": item.get("ai_response", "")
                })
            
            # 生成摘要
            import asyncio
            summary = asyncio.run(self.summarizer.summarize_messages(messages))
            
            if summary:
                # 标记所有未摘要记录
                for item in non_summary_items:
                    self.db.update_conversation_summary(item["id"], summary)
                
                print(f"✅ 历史压缩完成，摘要长度: {len(summary)} 字符")
                return True
            
            return False

        except Exception as e:
            print(f"⚠️ 摘要检查失败: {e}")
            return False

    async def stream_chat(self, question: str, session_id: str, user_id: str = None) -> AsyncGenerator[str, None]:
        """
        流式处理聊天请求

        Args:
            question: 用户问题
            session_id: 会话ID（必填）
            user_id: 用户ID（可选，用于 AI 工具调用时识别用户身份）

        Yields:
            SSE 格式的数据字符串
        """
        agent = self.agent
        full_response = ""
        client_disconnected = False

        # 设置当前会话ID到上下文，供工具函数使用
        set_current_session_id(session_id)

        # 如果提供了 user_id，保存到 session，供工具函数查询
        if user_id:
            self.db.update_session_user_id(session_id, user_id)

        # 每次对话前检查是否需要摘要
        self._check_and_summarize(session_id)

        try:
            # 直接传问题给 Agent，Agno 会自动从 agno_cache.db 加载历史
            print(f"🔵 [Agent] 开始处理: {question[:50]}...")
            for response in agent.run(question, session_id=session_id, stream=True):
                # 提取 content
                content = ""
                if hasattr(response, 'content') and response.content:
                    content = response.content
                elif hasattr(response, 'choices'):
                    for choice in response.choices:
                        if hasattr(choice, 'delta') and hasattr(choice.delta, 'content'):
                            content = choice.delta.content or ""

                if content:
                    full_response += content  # 拼接完整内容
                    try:
                        yield f"data: {json.dumps({'content': content}, ensure_ascii=False)}\n\n"
                    except (GeneratorExit, OSError):
                        # 客户端断开连接
                        client_disconnected = True
                        break

            # 发送完成信号（仅在正常完成时）
            if not client_disconnected:
                yield f"data: {json.dumps({'done': True, 'session_id': session_id}, ensure_ascii=False)}\n\n"

        finally:
            # 保存对话到外部数据库
            if full_response:
                self.db.save_conversation(session_id, question, full_response)

    def get_history(self, session_id: str, limit: int = 20) -> List[Dict]:
        """获取对话历史"""
        return self.db.get_conversation_history(session_id, limit)

    def get_history_by_user_id(self, user_id: str, limit: int = 20) -> List[Dict]:
        """通过用户ID获取对话历史（无会话则创建）"""
        session = self.db.get_session_by_user_id(user_id)
        if not session:
            session = self.db.create_session(user_id=user_id)
        return self.db.get_conversation_history(session["session_id"], limit)

    def get_or_create_session_by_id(self, id: int) -> Dict:
        """通过用户ID获取或创建session（每个用户独立的session）"""
        user_id = str(id)
        # 直接通过 user_id 查询，这是关键！
        session = self.db.get_session_by_user_id(user_id)
        if session:
            return {"id": session["id"], "session_id": session["session_id"]}
        # 没有则创建新的 session
        result = self.db.create_session(user_id=user_id)
        return {"id": result["id"], "session_id": result["session_id"]}

    def get_session_info(self, session_id: str) -> Optional[Dict]:
        """获取会话信息"""
        return self.db.get_session_info(session_id)

    def clear_session(self, session_id: str) -> bool:
        """清除会话"""
        return self.db.delete_session(session_id)

    def clear_conversation(self, session_id: str) -> bool:
        """清空对话记录（保留会话，删除对话记录）"""
        # 清空数据库中的对话记录
        self.db.clear_conversation_history(session_id)
        # 清空 agno_cache 中的记录
        self.db.clear_agno_cache(session_id)
        return True

    def list_sessions(self, limit: int = 100) -> List[Dict]:
        """获取所有会话列表"""
        return self.db.get_all_sessions(limit)

    def get_user_orders(self, user_id: str) -> List[Dict]:
        """获取用户的订单列表"""
        return self.db.get_orders_by_user(user_id)

    def get_all_orders(self, limit: int = 100) -> List[Dict]:
        """获取所有订单列表"""
        return self.db.get_all_orders(limit)


_chat_service = None


def get_chat_service() -> ChatService:
    """获取聊天服务实例"""
    global _chat_service

    if _chat_service is None:
        _chat_service = ChatService()

    return _chat_service
