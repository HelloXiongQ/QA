"""
服务层 - 订单业务处理
"""
from typing import List, Dict, Optional
from database.connection import get_db


class OrderService:
    """订单服务类"""

    def __init__(self):
        self.db = get_db()

    def get_orders_by_user(self, user_id: str) -> List[Dict]:
        """获取用户订单列表"""
        return self.db.get_orders_by_user(user_id)

    def get_all_orders(self, limit: int = 100) -> List[Dict]:
        """获取所有订单"""
        return self.db.get_all_orders(limit)

    def format_order(self, order: Dict) -> Dict:
        """格式化订单信息"""
        return {
            "订单ID": order["id"],
            "订单名称": order["order_name"],
            "订单金额": f"¥{order['amount']:.2f}",
            "订单状态": self.format_status(order["status"]),
            "订单描述": order["description"] or "无",
            "创建时间": order["created_at"]
        }

    def format_orders(self, orders: List[Dict]) -> List[Dict]:
        """批量格式化订单"""
        return [self.format_order(order) for order in orders]

    @staticmethod
    def format_status(status: str) -> str:
        """格式化订单状态为中文"""
        status_map = {
            "pending": "待处理",
            "processing": "处理中",
            "completed": "已完成",
            "cancelled": "已取消",
            "refunded": "已退款"
        }
        return status_map.get(status, status)


# 单例
_order_service = None

def get_order_service() -> OrderService:
    """获取订单服务实例"""
    global _order_service
    if _order_service is None:
        _order_service = OrderService()
    return _order_service