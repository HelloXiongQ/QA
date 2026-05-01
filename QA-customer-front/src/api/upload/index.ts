/**
 * 文件上传模块 API
 */
import http from '@/utils/request'
import type { UploadResponse } from '@/types'

export { UploadResponse }

export const uploadApi = {
  // 上传文件
  upload: (file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    return http.post<UploadResponse>('/api/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  }
}
