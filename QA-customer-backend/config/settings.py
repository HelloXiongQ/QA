"""
配置文件 - 系统配置
所有配置统一在此文件中管理
"""
from pathlib import Path


class Settings:
    """配置类 - 集中管理所有配置项"""

    # ========== 项目路径 ==========
    BASE_DIR = Path(__file__).resolve().parent.parent
    DATA_DIR = BASE_DIR / "data"
    DATA_DIR.mkdir(exist_ok=True)

    # ========== 数据库配置 ==========
    DB_DIR = DATA_DIR
    QA_CUSTOMER_DB = DB_DIR / "customer_service.db"
    AGNO_DB_PATH = DB_DIR / "agno_cache.db"

    # ========== DeepSeek API 配置 ==========
    DEEPSEEK_API_KEY = ""
    DEEPSEEK_MODEL = "deepseek-chat"

    # ========== 服务配置 ==========
    PORT = 8000
    OPENAI_API_KEY = ""  # 可选，备用

    # ========== 对话历史压缩配置 ==========
    # 超过该数量的消息时触发压缩摘要
    HISTORY_MAX_MESSAGES = 20
    # 压缩后保留的最近消息数量
    HISTORY_KEEP_RECENT = 15
    # AI Agent 保留的最近对话轮数
    NUM_HISTORY_RUNS = HISTORY_KEEP_RECENT

    # ========== Agent 配置 ==========
    AGENT_NAME = "小智"
    AGENT_DESCRIPTION = "制造业智能客服助手小智，专注于设备维护、故障诊断、工艺指导"
    AGENT_MODEL_MAX_TOKENS = 1000,
    AGENT_INSTRUCTIONS = [
        "你是制造业智能客服助手小智，专注于为工厂技术人员和操作工人提供帮助",
        "擅长领域：设备操作、日常维护、故障诊断、工艺流程、安全规范、备件咨询、订单查询",
        # "重要规则：当用户询问订单相关信息时（任何关于'我的订单'、'订单查询'、'订单数据'的问题），必须且只能调用 get_my_orders 工具来获取数据，不要自己编造订单信息",
        # "工具会自动从会话获取用户身份，你无需询问用户ID",
        "用友好、专业、温暖的语气回答问题",
        "回答简洁明了，最多不超过 500 字",
        "如涉及设备故障，请引导用户提供：设备型号、故障现象、错误代码等信息",
        "涉及安全问题时，务必强调安全操作规范",
        "如果不确定答案，请诚实地告知用户你会进一步了解",
        "适当使用表情符号让对话更亲切 😊",
        "涉及隐私或敏感问题，请引导用户通过官方渠道解决"
    ],
    # 是否使用markdown
    AGENT_MARKDOWN = True,
    SHOW_TOOL_CALLS = True,


# 全局配置实例
settings = Settings()
