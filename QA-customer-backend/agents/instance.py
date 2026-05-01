"""
Agent 实例管理
单例模式
"""
from agents.creator import create_manufacturing_agent

# 全局 Agent 实例
_manufacturing_agent = None


def get_manufacturing_agent():
    """获取制造业客服 Agent 实例"""
    global _manufacturing_agent

    if _manufacturing_agent is None:
        _manufacturing_agent = create_manufacturing_agent()

    return _manufacturing_agent


def reset_agents():
    """重置 Agent 实例"""
    global _manufacturing_agent
    _manufacturing_agent = None