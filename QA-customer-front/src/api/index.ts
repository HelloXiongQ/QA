/**
 * API 模块统一导出
 * 按功能模块分层：
 * - chat: 聊天相关（流式接口）
 * - conversation: 会话历史
 * - user: 用户信息
 * - upload: 文件上传
 */

// 从 types 重新导出类型
export * from '@/types'

// 聊天模块
export { chatStreamApi } from '@/api/chat'

// 会话历史模块
export { sessionApi } from '@/api/conversation'

// 用户模块
export { userApi } from '@/api/user'

// 文件上传模块
export { uploadApi } from '@/api/upload'
