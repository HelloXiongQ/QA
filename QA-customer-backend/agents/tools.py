"""
Agent 工具函数 - 订单查询相关
用于 AI Agent 调用
"""
import json
from contextvars import ContextVar

from agno.tools import tool

from database.connection import get_db


# 请求级别的上下文变量
_current_session_id: ContextVar[str] = ContextVar('current_session_id', default=None)


def set_current_session_id(session_id: str):
    """设置当前会话ID（在请求开始时调用）"""
    _current_session_id.set(session_id)


def get_current_session_id() -> str:
    """获取当前会话ID"""
    return _current_session_id.get()


@tool(
    description="""
    查询当前用户的订单信息。
    当用户询问"我的订单"、"订单查询"、"订单数据"时使用。

    Returns:
        用户的订单列表，格式为 JSON 字符串
    """
)
def get_orders_by_session() -> str:
    """
    查询当前用户的订单信息。
    当用户询问"我的订单"、"订单查询"、"订单数据"时使用。

    Returns:
        用户的订单列表，格式为 JSON 字符串
    """
    try:
        # 从上下文获取 session_id
        session_id = get_current_session_id()
        print(f"🔧 [Tool] get_my_orders 被调用, session_id={session_id}")

        if not session_id:
            print(f"❌ [Tool] 无法获取 session_id")
            return json.dumps({
                "success": False,
                "error": "无法获取会话信息，请刷新页面后重试"
            }, ensure_ascii=False)

        db = get_db()

        # 从 session 获取 user_id
        user_id = db.get_session_user_id(session_id)
        print(f"🔧 [Tool] 查到 user_id={user_id}")

        if not user_id:
            print(f"❌ [Tool] session 没有关联 user_id")
            return json.dumps({
                "success": False,
                "error": "无法识别用户身份，请确保您已登录"
            }, ensure_ascii=False)

        orders = db.get_orders_by_user(user_id)
        print(f"🔧 [Tool] 查到 {len(orders)} 条订单")

        if not orders:
            return json.dumps({
                "success": True,
                "orders": [],
                "message": "您暂无订单记录"
            }, ensure_ascii=False)

        # 格式化订单信息
        from services.order_service import get_order_service
        service = get_order_service()
        formatted = service.format_orders(orders)

        return json.dumps({
            "success": True,
            "orders": formatted
        }, ensure_ascii=False, indent=2)

    except Exception as e:
        print(f"❌ [Tool] 异常: {e}")
        return json.dumps({"success": False, "error": str(e)}, ensure_ascii=False)

@tool(
    description="""
     根据用户ID查询该用户的订单信息。
    当用户询问自己的订单情况、订单状态、订单详情时使用。

    Args:
        user_id: 用户ID（必填）

    Returns:
        用户的订单列表，格式为 JSON 字符串
    """
)
def get_orders_by_user_id(user_id: str) -> str:
    """
    根据用户ID查询该用户的订单信息。
    当用户询问自己的订单情况、订单状态、订单详情时使用。

    Args:
        user_id: 用户ID（必填）

    Returns:
        用户的订单列表，格式为 JSON 字符串
    """
    try:
        from services.order_service import get_order_service
        service = get_order_service()
        orders = service.get_orders_by_user(user_id)

        if not orders:
            return json.dumps({
                "success": True,
                "orders": [],
                "message": "该用户暂无订单记录"
            }, ensure_ascii=False)

        formatted = service.format_orders(orders)

        return json.dumps({
            "success": True,
            "orders": formatted
        }, ensure_ascii=False, indent=2)

    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, ensure_ascii=False)

@tool(
    description="""
    查询所有订单信息。
    当管理员或客服需要查看所有用户的订单情况时使用。
    """
)
def get_all_orders() -> str:
    """
    查询所有订单信息。
    当管理员或客服需要查看所有用户的订单情况时使用。

    Returns:
        所有订单列表，格式为 JSON 字符串
    """
    try:
        from services.order_service import get_order_service
        service = get_order_service()
        orders = service.get_all_orders()

        if not orders:
            return json.dumps({
                "success": True,
                "orders": [],
                "message": "暂无订单记录"
            }, ensure_ascii=False)

        formatted = service.format_orders(orders)
        # 为所有订单添加用户ID
        for i, order in enumerate(orders):
            formatted[i]["用户ID"] = order["user_id"]

        return json.dumps({
            "success": True,
            "orders": formatted
        }, ensure_ascii=False, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, ensure_ascii=False)


# 导出工具函数列表
ORDER_TOOL_FUNCTIONS = [get_orders_by_session, get_orders_by_user_id, get_all_orders]
