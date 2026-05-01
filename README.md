# 智能客服项目

这是一个基于 AI 的智能客服系统，前端使用 Vue 3 + Element Plus + Pinia + Vue Router，后端使用 FastAPI + Agno。

## 项目结构

```
QA-customer/
├── QA-customer-front/    # 前端项目 (Vue 3)
└── QA-customer-backend/  # 后端项目 (FastAPI + Agno)
```

## 后端设置

1. **安装依赖**：
```bash
pip install fastapi uvicorn agno
```

2. **配置环境变量**：
```bash
export OPENAI_API_KEY=your-api-key  # Linux/Mac
set OPENAI_API_KEY=your-api-key     # Windows
```

3. **启动服务**：
```bash
cd QA-customer-backend
python main.py
```

后端服务将在 http://localhost:8000 运行

## 前端设置

1. **安装依赖**：
```bash
cd QA-customer-front
npm install
```

2. **启动开发服务器**：
```bash
npm run dev
```

前端服务将在 http://localhost:5173 运行

## API 接口

### POST /api/chat
智能客服聊天接口

**请求体**：
```json
{
  "question": "你好，请问你们的产品有什么特点？"
}
```

**响应**：
```json
{
  "answer": "您好！我们的产品具有以下特点..."
}
```

## 技术栈

### 前端
- Vue 3
- TypeScript
- Element Plus
- Pinia (状态管理)
- Vue Router

### 后端
- FastAPI
- Agno (AI Agent 框架)
- Uvicorn (ASGI 服务器)
