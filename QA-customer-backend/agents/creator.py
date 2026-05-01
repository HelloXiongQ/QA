"""
Agent 创建工厂
"""
from agno.agent import Agent
from agno.models.deepseek import DeepSeek
from agno.db.sqlite import SqliteDb
from agno.tools.function import Function

from config import settings
from agents.tools import get_orders_by_session, get_orders_by_user_id, get_all_orders


def create_order_tools():
    """创建订单工具实例"""
    tools = [
        get_orders_by_session,
        get_orders_by_user_id,
        get_all_orders,
    ]
    return tools


def create_manufacturing_agent(model_id: str = None) -> Agent:
    """
    创建制造业智能客服 Agent（DeepSeek 版本）

    双数据库架构：
    - 用户数据库 (qa_customer.db): 完整对话记录，用于展示
    - Agno 数据库 (agno_cache.db): AI 上下文管理，自动注入历史

    Args:
        model_id: 模型 ID，默认从配置读取

    Returns:
        配置好的 Agent 实例
    """
    model_id = model_id or settings.DEEPSEEK_MODEL

    return Agent(
        name=settings.AGENT_NAME,
        model=DeepSeek(
            id=model_id,
            api_key=settings.DEEPSEEK_API_KEY
        ),
        description=settings.AGENT_DESCRIPTION,
        # Agent 工具
        tools=create_order_tools(),
        # Agno 数据库配置
        db=SqliteDb(db_file=str(settings.AGNO_DB_PATH)),
        add_history_to_context=True,
        num_history_runs=settings.NUM_HISTORY_RUNS,
        # 指令
        instructions=settings.AGENT_INSTRUCTIONS,
        markdown=settings.AGENT_MARKDOWN,
    )
