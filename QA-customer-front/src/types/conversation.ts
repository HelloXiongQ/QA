// ============ 会话相关类型 ============

// 会话信息
export interface Conversation {
  id: string
  title: string
  createdAt: string
  updatedAt: string
  messageCount: number
}

// 获取会话列表参数
export interface GetConversationListParams {
  page?: number
  pageSize?: number
}
