"""
数据库初始化脚本
负责创建数据库表结构
"""
from typing import List

# 建表 SQL 语句列表
CREATE_TABLES_SQL = [
    # 创建会话表
    """
    CREATE TABLE IF NOT EXISTS sessions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT UNIQUE NOT NULL,
        user_id TEXT UNIQUE NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        message_count INTEGER DEFAULT 0
    )
    """,
    # 创建对话记录表
    """
    CREATE TABLE IF NOT EXISTS conversations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        user_message TEXT NOT NULL,
        ai_response TEXT NOT NULL,
        model TEXT DEFAULT 'deepseek-chat',
        tokens_used INTEGER,
        is_summary BOOLEAN DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (session_id) REFERENCES sessions(session_id)
    )
    """,
    # 创建订单表
    """
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id TEXT NOT NULL,
        order_name TEXT NOT NULL,
        amount DECIMAL(10, 2) NOT NULL,
        status TEXT NOT NULL DEFAULT 'pending',
        description TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    # 创建索引
    """
    CREATE INDEX IF NOT EXISTS idx_session_id
    ON conversations(session_id)
    """,
    # 创建索引
    """
    CREATE INDEX IF NOT EXISTS idx_created_at
    ON conversations(created_at)
    """,
    # 订单表索引
    """
    CREATE INDEX IF NOT EXISTS idx_orders_user_id
    ON orders(user_id)
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_orders_status
    ON orders(status)
    """,
"""
CREATE INDEX IF NOT EXISTS idx_orders_created_at
    ON orders(created_at)
    """
]

# 数据库迁移 SQL
MIGRATION_SQL = [
    # 添加 user_id 字段（如果不存在）
    "ALTER TABLE sessions ADD COLUMN user_id TEXT",
]

# 初始化数据库
def init_database(cursor):
    """
    执行数据库初始化

    Args:
        cursor: 数据库 cursor 对象
    """
    for sql in CREATE_TABLES_SQL:
        cursor.execute(sql)


def migrate_database(cursor, existing_tables: List[str]):
    """
    执行数据库迁移

    Args:
        cursor: 数据库 cursor 对象
        existing_tables: 已存在的表列表
    """
    if 'sessions' in existing_tables:
        # 检查 sessions 表是否有 user_id 列
        cursor.execute("PRAGMA table_info(sessions)")
        columns = [row[1] for row in cursor.fetchall()]

        if 'user_id' not in columns:
            try:
                cursor.execute("ALTER TABLE sessions ADD COLUMN user_id TEXT")
                print("✅ 已添加 user_id 字段到 sessions 表")
            except Exception as e:
                print(f"⚠️ 添加 user_id 失败: {e}")

    if 'conversations' in existing_tables:
        # 检查 conversations 表是否有 is_summary 列
        cursor.execute("PRAGMA table_info(conversations)")
        columns = [row[1] for row in cursor.fetchall()]

        if 'is_summary' not in columns:
            try:
                cursor.execute("ALTER TABLE conversations ADD COLUMN is_summary BOOLEAN DEFAULT 0")
                print("✅ 已添加 is_summary 字段到 conversations 表")
            except Exception as e:
                print(f"⚠️ 添加 is_summary 失败: {e}")
