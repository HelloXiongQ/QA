"""
数据库连接和操作层
提供数据库连接管理和 CRUD 操作
"""
import sqlite3
import uuid
from typing import Optional, List
from datetime import datetime
from contextlib import contextmanager

from config import settings
from .init_db import init_database, migrate_database


class DatabaseManager:
    """数据库管理器"""

    def __init__(self, db_path: str = None):
        """
        初始化数据库管理器

        Args:
            db_path: 数据库文件路径，默认使用 config 中的 qa_customer.db
        """
        if db_path is None:
            db_path = str(settings.QA_CUSTOMER_DB)
        self.db_path = db_path
        self._init_database()

    @contextmanager
    def get_connection(self):
        """获取数据库连接的上下文管理器"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def _init_database(self):
        """初始化数据库表"""
        print(f"📁 数据库路径: {self.db_path}")

        with self.get_connection() as conn:
            cursor = conn.cursor()

            # 检查是否已有表
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            existing_tables = [row[0] for row in cursor.fetchall()]
            print(f"📋 现有表: {existing_tables}")

            # 执行初始化脚本
            init_database(cursor)

            # 执行迁移（处理已有数据库的字段变更）
            migrate_database(cursor, existing_tables)

            # 验证表创建结果
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            final_tables = [row[0] for row in cursor.fetchall()]
            print(f"✅ 数据库表: {final_tables}")

    # ==================== 会话管理 ====================

    def create_session(self, session_id: str = None, user_id: str = None) -> dict:
        """
        创建新会话（用户已存在会话时返回已有会话）

        Args:
            session_id: 会话ID，默认自动生成UUID
            user_id: 用户ID（必填）

        Returns:
            包含id和session_id的字典
        """
        # 检查用户是否已有会话
        existing = self.get_session_by_user_id(user_id)
        if existing:
            return existing

        if session_id is None:
            session_id = str(uuid.uuid4())

        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO sessions (session_id, user_id)
                VALUES (?, ?)
            """, (session_id, user_id))

            return {
                "id": cursor.lastrowid,
                "session_id": session_id,
                "user_id": user_id
            }

    def get_session_by_user_id(self, user_id: str) -> Optional[dict]:
        """
        通过用户ID获取会话信息

        Args:
            user_id: 用户ID

        Returns:
            会话信息字典，不存在则返回 None
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT id, session_id, user_id, created_at, updated_at, message_count
                FROM sessions
                WHERE user_id = ?
            """, (user_id,))

            row = cursor.fetchone()

            if row:
                return {
                    "id": row["id"],
                    "session_id": row["session_id"],
                    "user_id": row["user_id"],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"],
                    "message_count": row["message_count"]
                }

            return None

    def get_session_id_by_id(self, id: int) -> Optional[str]:
        """
        通过数据库自增id获取session_id

        Args:
            id: 数据库自增主键

        Returns:
            session_id字符串，不存在则返回None
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT session_id FROM sessions WHERE id = ?
            """, (id,))

            row = cursor.fetchone()
            return row["session_id"] if row else None

    def get_session_info(self, session_id: str) -> Optional[dict]:
        """
        获取会话信息

        Args:
            session_id: 会话ID

        Returns:
            会话信息字典，不存在则返回 None
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT id, session_id, user_id, created_at, updated_at, message_count
                FROM sessions
                WHERE session_id = ?
            """, (session_id,))

            row = cursor.fetchone()

            if row:
                return {
                    "id": row["id"],
                    "session_id": row["session_id"],
                    "user_id": row["user_id"],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"],
                    "message_count": row["message_count"]
                }
            return None

    def get_all_sessions(self, limit: int = 100) -> List[dict]:
        """
        获取所有会话列表

        Args:
            limit: 返回记录数量限制

        Returns:
            会话列表
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT id, session_id, created_at, updated_at, message_count
                FROM sessions
                ORDER BY updated_at DESC
                LIMIT ?
            """, (limit,))

            rows = cursor.fetchall()
            return [
                {
                    "id": row["id"],
                    "session_id": row["session_id"],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"],
                    "message_count": row["message_count"]
                }
                for row in rows
            ]

    def update_session_user_id(self, session_id: str, user_id: str) -> bool:
        """
        更新会话的用户ID（用于 AI 工具调用时识别用户身份）

        Args:
            session_id: 会话ID
            user_id: 用户ID

        Returns:
            是否更新成功
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                UPDATE sessions
                SET user_id = ?, updated_at = CURRENT_TIMESTAMP
                WHERE session_id = ?
            """, (user_id, session_id))

            return cursor.rowcount > 0

    def get_session_user_id(self, session_id: str) -> Optional[str]:
        """
        获取会话的用户ID

        Args:
            session_id: 会话ID

        Returns:
            用户ID，不存在则返回 None
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT user_id FROM sessions WHERE session_id = ?
            """, (session_id,))

            row = cursor.fetchone()
            return row["user_id"] if row else None

    def delete_session(self, session_id: str) -> bool:
        """
        删除会话及其所有对话记录

        Args:
            session_id: 会话ID

        Returns:
            是否删除成功
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # 删除对话记录
            cursor.execute("""
                DELETE FROM conversations WHERE session_id = ?
            """, (session_id,))

            # 删除会话
            cursor.execute("""
                DELETE FROM sessions WHERE session_id = ?
            """, (session_id,))

            return cursor.rowcount > 0

    # ==================== 对话记录 ====================

    def save_conversation(
        self,
        session_id: str,
        user_message: str,
        ai_response: str,
        model: str = "deepseek-chat",
        tokens_used: Optional[int] = None,
        is_summary: bool = False
    ) -> int:
        """
        保存对话记录

        Args:
            session_id: 会话ID
            user_message: 用户消息
            ai_response: AI 回复
            model: 使用的模型
            tokens_used: 使用的 token 数量
            is_summary: 是否为摘要记录

        Returns:
            记录ID
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # 确保会话存在
            cursor.execute("""
                INSERT OR IGNORE INTO sessions (session_id)
                VALUES (?)
            """, (session_id,))

            # 更新会话统计
            cursor.execute("""
                UPDATE sessions
                SET updated_at = CURRENT_TIMESTAMP,
                    message_count = message_count + 1
                WHERE session_id = ?
            """, (session_id,))

            # 保存对话记录
            cursor.execute("""
                INSERT INTO conversations
                (session_id, user_message, ai_response, model, tokens_used, is_summary)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (session_id, user_message, ai_response, model, tokens_used, is_summary))

            return cursor.lastrowid

    def get_conversation_history(
        self,
        session_id: str,
        limit: int = 20
    ) -> List[dict]:
        """
        获取对话历史

        Args:
            session_id: 会话ID
            limit: 返回记录数量限制

        Returns:
            对话记录列表
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    user_message,
                    ai_response,
                    created_at,
                    model,
                    tokens_used,
                    is_summary
                FROM conversations
                WHERE session_id = ?
                ORDER BY created_at DESC
                LIMIT ?
            """, (session_id, limit))

            rows = cursor.fetchall()
            return [
                {
                    "user_message": row["user_message"],
                    "ai_response": row["ai_response"],
                    "created_at": row["created_at"],
                    "model": row["model"],
                    "tokens_used": row["tokens_used"],
                    "is_summary": bool(row["is_summary"])
                }
                for row in rows
            ]

    def get_all_conversations(self, session_id: str) -> List[dict]:
        """
        获取会话的所有对话记录（用于摘要检查）

        Args:
            session_id: 会话ID

        Returns:
            完整对话记录列表
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    user_message,
                    ai_response,
                    created_at,
                    is_summary
                FROM conversations
                WHERE session_id = ?
                ORDER BY created_at ASC
            """, (session_id,))

            rows = cursor.fetchall()
            return [
                {
                    "user_message": row["user_message"],
                    "ai_response": row["ai_response"],
                    "created_at": row["created_at"],
                    "is_summary": bool(row["is_summary"])
                }
                for row in rows
            ]

    def clear_conversation_history(self, session_id: str) -> bool:
        """
        清除会话的所有对话记录（保留会话本身）

        Args:
            session_id: 会话ID

        Returns:
            是否清除成功
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                DELETE FROM conversations WHERE session_id = ?
            """, (session_id,))

            # 重置会话消息计数
            cursor.execute("""
                UPDATE sessions
                SET message_count = 0
                WHERE session_id = ?
            """, (session_id,))

        return True

    def update_conversation_summary(self, conversation_id: int, summary: str) -> bool:
        """
        标记对话记录为摘要

        Args:
            conversation_id: 对话记录ID
            summary: 摘要内容

        Returns:
            是否更新成功
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                UPDATE conversations
                SET is_summary = 1,
                    ai_response = ai_response || CHAR(10) || '[摘要]: ' || ?
                WHERE id = ?
            """, (summary, conversation_id))

            return cursor.rowcount > 0

    def count_non_summary_conversations(self, session_id: str) -> int:
        """
        统计未摘要的对话数量

        Args:
            session_id: 会话ID

        Returns:
            is_summary=0 的记录数量
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT COUNT(*) FROM conversations
                WHERE session_id = ? AND is_summary = 0
            """, (session_id,))
            return cursor.fetchone()[0]

    def clear_agno_cache(self, session_id: str) -> bool:
        """
        清理 Agno 缓存数据库中对应 session_id 的记录

        Args:
            session_id: 会话ID

        Returns:
            是否清理成功
        """
        try:
            from config import settings
            import os
            
            if not settings.AGNO_DB_PATH.exists():
                return True  # 数据库不存在，视为成功

            conn = sqlite3.connect(str(settings.AGNO_DB_PATH))
            cursor = conn.cursor()

            # 删除对应 session_id 的历史记录
            cursor.execute("""
                DELETE FROM messages WHERE session_id = ?
            """, (session_id,))

            cursor.execute("""
                DELETE FROM runs WHERE session_id = ?
            """, (session_id,))

            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"⚠️ 清理 agno_cache 失败: {e}")
            return False

    # ==================== 订单管理 ====================

    def create_order(
        self,
        user_id: str,
        order_name: str,
        amount: float,
        status: str = "pending",
        description: str = None
    ) -> int:
        """
        创建订单

        Args:
            user_id: 用户ID
            order_name: 订单名称
            amount: 订单金额
            status: 订单状态
            description: 订单简述

        Returns:
            订单ID
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO orders (user_id, order_name, amount, status, description)
                VALUES (?, ?, ?, ?, ?)
            """, (user_id, order_name, amount, status, description))

            return cursor.lastrowid

    def get_orders_by_user(self, user_id: str, limit: int = 50) -> List[dict]:
        """
        获取用户的订单列表

        Args:
            user_id: 用户ID
            limit: 返回数量限制

        Returns:
            订单列表
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT id, user_id, order_name, amount, status, description, created_at, updated_at
                FROM orders
                WHERE user_id = ?
                ORDER BY created_at DESC
                LIMIT ?
            """, (user_id, limit))

            rows = cursor.fetchall()
            return [
                {
                    "id": row["id"],
                    "user_id": row["user_id"],
                    "order_name": row["order_name"],
                    "amount": float(row["amount"]),
                    "status": row["status"],
                    "description": row["description"],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"]
                }
                for row in rows
            ]

    def get_all_orders(self, limit: int = 100) -> List[dict]:
        """
        获取所有订单

        Args:
            limit: 返回数量限制

        Returns:
            订单列表
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT id, user_id, order_name, amount, status, description, created_at, updated_at
                FROM orders
                ORDER BY created_at DESC
                LIMIT ?
            """, (limit,))

            rows = cursor.fetchall()
            return [
                {
                    "id": row["id"],
                    "user_id": row["user_id"],
                    "order_name": row["order_name"],
                    "amount": float(row["amount"]),
                    "status": row["status"],
                    "description": row["description"],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"]
                }
                for row in rows
            ]

    def get_order_by_id(self, order_id: int) -> Optional[dict]:
        """
        根据ID获取订单

        Args:
            order_id: 订单ID

        Returns:
            订单信息
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT id, user_id, order_name, amount, status, description, created_at, updated_at
                FROM orders
                WHERE id = ?
            """, (order_id,))

            row = cursor.fetchone()
            if row:
                return {
                    "id": row["id"],
                    "user_id": row["user_id"],
                    "order_name": row["order_name"],
                    "amount": float(row["amount"]),
                    "status": row["status"],
                    "description": row["description"],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"]
                }
            return None

    def update_order_status(self, order_id: int, status: str) -> bool:
        """
        更新订单状态

        Args:
            order_id: 订单ID
            status: 新状态

        Returns:
            是否更新成功
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                UPDATE orders
                SET status = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (status, order_id))

            return cursor.rowcount > 0

    def get_orders_by_status(self, status: str) -> List[dict]:
        """
        按状态获取订单

        Args:
            status: 订单状态

        Returns:
            订单列表
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT id, user_id, order_name, amount, status, description, created_at, updated_at
                FROM orders
                WHERE status = ?
                ORDER BY created_at DESC
            """, (status,))

            rows = cursor.fetchall()
            return [
                {
                    "id": row["id"],
                    "user_id": row["user_id"],
                    "order_name": row["order_name"],
                    "amount": float(row["amount"]),
                    "status": row["status"],
                    "description": row["description"],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"]
                }
                for row in rows
            ]


# 创建全局数据库实例
db_manager = DatabaseManager()


def get_db() -> DatabaseManager:
    """获取数据库管理器实例"""
    return db_manager
