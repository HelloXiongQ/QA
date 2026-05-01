"""
对话历史压缩服务
当历史消息超过阈值时，自动压缩成摘要
"""
from typing import Optional, List, Dict, Any
from agno.agent import Agent
from agno.models.deepseek import DeepSeek

from config import settings

# 摘要配置（从 config 读取）
MAX_MESSAGES_BEFORE_SUMMARY = settings.HISTORY_MAX_MESSAGES

SUMMARY_INSTRUCTION = """你是一个对话摘要助手。请将以下对话历史压缩成一个简洁的摘要。

要求：
1. 保留关键问题、解决方案、决定和结论
2. 保留重要的上下文信息（如设备型号、故障类型等）
3. 压缩后的摘要应保留对话的核心脉络
4. 不要添加解释或评论，直接输出摘要
5. 用中文回答

对话历史：
{messages}

摘要："""


class HistorySummarizer:
    """对话历史压缩器"""

    def __init__(self, model_id: str = None):
        self.model_id = model_id or settings.DEEPSEEK_MODEL
        self._summarizer_agent = None

    @property
    def summarizer_agent(self) -> Agent:
        """懒加载摘要 Agent"""
        if self._summarizer_agent is None:
            self._summarizer_agent = Agent(
                name="摘要助手",
                model=DeepSeek(
                    id=self.model_id,
                    api_key=settings.DEEPSEEK_API_KEY
                ),
                instructions=[
                    "你是一个专业的对话摘要助手",
                    "擅长提取关键信息，生成简洁准确的摘要",
                    "直接输出摘要内容，不要添加前缀或解释"
                ],
                markdown=False,
            )
        return self._summarizer_agent

    def count_messages(self, messages: List[Dict[str, Any]]) -> int:
        """计算消息数量（排除摘要消息）"""
        return len([m for m in messages if m.get("role") != "summary"])

    def extract_conversation_for_summary(
        self,
        messages: List[Dict[str, Any]],
        exclude_summary: bool = True
    ) -> List[Dict[str, Any]]:
        """
        提取需要压缩的消息（排除已压缩的摘要）

        Args:
            messages: 原始消息列表
            exclude_summary: 是否排除摘要消息

        Returns:
            需要压缩的消息列表
        """
        if exclude_summary:
            return [m for m in messages if m.get("role") != "summary"]
        return messages

    def format_messages_for_summary(
        self,
        messages: List[Dict[str, Any]]
    ) -> str:
        """
        将消息格式化为可读的文本

        Args:
            messages: 消息列表

        Returns:
            格式化的文本
        """
        lines = []
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")

            # 格式化角色名称
            if role == "user":
                role_name = "用户"
            elif role == "assistant":
                role_name = "小智"
            elif role == "system":
                role_name = "系统"
            else:
                role_name = role

            lines.append(f"【{role_name}】: {content}")

        return "\n\n".join(lines)

    async def summarize_messages(
        self,
        messages: List[Dict[str, Any]]
    ) -> Optional[str]:
        """
        对消息历史进行摘要压缩

        Args:
            messages: 原始消息列表

        Returns:
            摘要内容，如果消息太少则返回 None
        """
        # 检查是否需要摘要
        message_count = self.count_messages(messages)
        if message_count <= MAX_MESSAGES_BEFORE_SUMMARY:
            return None

        # 提取需要压缩的消息
        messages_to_summarize = self.extract_conversation_for_summary(messages)

        # 格式化为文本
        formatted = self.format_messages_for_summary(messages_to_summarize)

        # 构建提示词
        prompt = SUMMARY_INSTRUCTION.format(messages=formatted)

        try:
            # 调用 AI 生成摘要
            response = self.summarizer_agent.run(prompt)
            summary = response.content if response and response.content else None

            if summary and len(summary.strip()) > 10:
                return summary.strip()
            return None

        except Exception as e:
            print(f"❌ 摘要生成失败: {e}")
            return None

    def should_summarize(self, messages: List[Dict[str, Any]]) -> bool:
        """
        检查是否需要进行摘要

        Args:
            messages: 消息列表

        Returns:
            是否需要摘要
        """
        message_count = self.count_messages(messages)
        return message_count > MAX_MESSAGES_BEFORE_SUMMARY


# 全局实例
_history_summarizer: Optional[HistorySummarizer] = None


def get_history_summarizer(model_id: str = None) -> HistorySummarizer:
    """获取摘要器实例"""
    global _history_summarizer

    if _history_summarizer is None:
        _history_summarizer = HistorySummarizer(model_id=model_id)

    return _history_summarizer


def reset_summarizer():
    """重置摘要器"""
    global _history_summarizer
    _history_summarizer = None