/**
 * 用户模块 API
 */
import http from '@/utils/request'
import type { UserInfo } from '@/types'

export { UserInfo }

export const userApi = {
  // 获取用户信息
  getInfo: (id: string) => http.get<UserInfo>(`/api/user/${id}`),

  // 更新用户信息
  update: (id: string, data: Partial<UserInfo>) => http.put<UserInfo>(`/api/user/${id}`, data),

  // 删除用户
  delete: (id: string) => http.delete(`/api/user/${id}`)
}
