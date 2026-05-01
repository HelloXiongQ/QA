---
name: session-id-api-impl
overview: 为智能客服系统添加基于 session_id 的会话管理接口，包括：新增通过 id 获取 session_id 的接口、确保 chat 接口强制要求 session_id、完善用户端会话列表接口。
---

根据需求分析，我来创建实施计划：

<invoke name="create_plan">
<parameter name="plan">
<plan_result>
<req>

## 产品需求

完善会话管理功能，实现以下流程：

1. 通过 `id`（数据库自增主键）获取 `session_id`
2. `session_id` 用于 AI 对话识别和历史记录关联
3. Chat 接口必须携带 `session_id`
4. 提供用户接口生成和加载 `session_id` 给前端
5. 历史对话记录通过 `session_id` 访问

## 核心功能

- 新增按 `id` 获取 `session_id` 的接口
- 新增创建会话接口（生成 session_id）
- 修改 chat 接口强制要求 session_id
- 新增获取用户会话列表接口
</req>
<tech>

## 技术方案

### 目录结构

```
QA-customer-backend/
├── database/
│   └── connection.py    # [MODIFY] 添加按id获取session_id方法
├── routers/
│   └── chat.py          # [MODIFY] 添加/修改API接口
└── models/
    └── schemas.py       # [MODIFY] 添加请求/响应模型
```

### 接口设计

| 接口 | 方法 | 参数 | 功能 |
| --- | --- | --- | --- |
| `/api/session` | POST | - | 创建新会话，返回 session_id |
| `/api/session/{id}` | GET | id | 通过数据库id获取 session_id |
| `/api/chat/stream` | POST | session_id (必填), question | 聊天接口 |
| `/api/sessions` | GET | - | 获取用户所有会话列表 |
| `/api/history/{session_id}` | GET | session_id | 获取历史对话 |


### 数据库修改

- 新增方法 `get_session_id_by_id(id: int)` - 通过自增id获取session_id
- 修改 sessions 表返回包含 id 字段
</tech>
<todolist>
<item id="add-session-id-by-id">在 database/connection.py 添加 get_session_id_by_id(id) 方法</item>
<item id="add-schemas">在 models/schemas.py 添加 CreateSessionResponse 和修改 ChatRequest</item>
<item id="modify-chat-routes">在 routers/chat.py 添加 POST /session 和 GET /session/{id} 接口，修改 chat 接口强制 session_id</item>
<item id="update-chat-service">在 services/chat_service.py 添加对应服务方法</item>
</todolist>
</plan_result>
</parameter>
</invoke>
</minimax:tool_call>