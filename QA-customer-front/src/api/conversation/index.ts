/**
 * 会话模块 API
 */
import http from '@/utils/request'
import type { Conversation, GetConversationListParams } from '@/types'

export type { Conversation, GetConversationListParams }

// 会话信息接口（与后端 SessionInfo 对应）
export interface SessionInfo {
  id: number
  session_id: string
  created_at: string
  updated_at: string
  message_count: number
}

// 创建会话响应
export interface CreateSessionResponse {
  id: number
  session_id: string
}

// 会话历史记录
export interface ChatHistoryItem {
  role: 'user' | 'assistant'
  content: string
  created_at: string
}

export const sessionApi = {
  // 创建新会话
  create: () => 
    http.post<CreateSessionResponse>('/api/session'),

  // 通过数据库id获取 session_id
  getSessionIdById: (id: number) =>
    http.get<{ id: number; session_id: string }>(`/api/session/${id}`),

  // 获取用户所有会话列表
  getList: (limit: number = 100) =>
    http.get<{ count: number; sessions: SessionInfo[] }>('/api/sessions', { limit }),

  // 获取会话详情
  getSession: (sessionId: string) =>
    http.get<SessionInfo>(`/api/session/${sessionId}`),

  // 删除会话
  delete: (sessionId: string) =>
    http.delete(`/api/session/${sessionId}`),

  // 清空对话记录（保留会话）
  clearConversation: (sessionId: string) =>
    http.post(`/api/clear/${sessionId}`),

  // 获取历史对话
  getHistory: (sessionId: string, limit: number = 20) =>
    http.get<{ session_id: string; count: number; history: ChatHistoryItem[] }>(
      `/api/history/${sessionId}`,
      { limit }
    )
}
