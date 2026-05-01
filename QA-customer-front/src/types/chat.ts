// ============ 聊天相关类型 ============

// 聊天请求参数
export interface ChatRequest {
  question: string
  sessionId?: string
}

// 流式事件类型
export interface StreamChunk {
  content?: string
  done?: boolean
  sessionId?: string
  error?: string
}

// 流式回调类型
export type StreamCallback = (chunk: StreamChunk) => void
