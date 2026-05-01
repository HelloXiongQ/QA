/**
 * 聊天模块 API
 */
import type { ChatRequest, StreamChunk, StreamCallback } from '@/types'

export type { ChatRequest, StreamChunk, StreamCallback }

/**
 * 流式发送消息
 */
export const chatStreamApi = {
  send: (
    data: ChatRequest,
    onChunk: StreamCallback,
    onError?: (error: Error) => void
  ) => {
    const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'
    const url = `${baseUrl}/api/chat/stream`
    console.log('[Chat API] 请求URL:', url)

    fetch(url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        question: data.question,
        session_id: data.sessionId
      })
    })
      .then(async (response) => {
        if (!response.ok) {
          throw new Error(`请求失败: ${response.status}`)
        }

        const reader = response.body?.getReader()
        if (!reader) {
          throw new Error('无法读取响应流')
        }

        const decoder = new TextDecoder()
        let buffer = ''
        let chunkCount = 0

        try {
          while (true) {
            const { done, value } = await reader.read()
            if (done) break

            buffer += decoder.decode(value, { stream: true })
            const lines = buffer.split('\n')
            buffer = lines.pop() || ''

            for (const line of lines) {
              const trimmedLine = line.trim()
              if (!trimmedLine) continue

              // 支持多种 SSE 格式
              let jsonStr = ''
              if (trimmedLine.startsWith('data: ')) {
                jsonStr = trimmedLine.slice(6).trim()
              } else if (trimmedLine.startsWith('{')) {
                jsonStr = trimmedLine
              }

              if (jsonStr) {
                try {
                  const jsonData = JSON.parse(jsonStr) as StreamChunk
                  chunkCount++
                  console.log(`[Chat API] 第${chunkCount}个数据块:`, jsonData)
                  onChunk(jsonData)
                  if (jsonData.done || jsonData.error) {
                    console.log('[Chat API] 流结束')
                    return
                  }
                } catch (e) {
                  console.warn('[Chat API] 解析SSE数据失败:', e, '原文:', jsonStr)
                }
              }
            }
          }
        } finally {
          reader.releaseLock()
        }
      })
      .catch((error) => {
        console.error('[Chat API] 请求错误:', error)
        onError?.(error as Error)
      })
  }
}
