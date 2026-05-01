<template>
  <div class="home">
    <!-- 主对话区域 -->
    <div class="chat-container">
      <!-- 装饰背景 -->
      <div class="chat-decoration"></div>

      <!-- Header -->
      <ChatHeader :title="'智能客服助手'" status="在线" @clear="handleClearConversation" />

      <!-- Content -->
      <MessageContent :messages="messages" :is-streaming="isStreaming" ref="messageContentRef" />

      <!-- Bottom -->
      <ChatBottom
        :disabled="isStreaming"
        placeholder="输入消息..."
        @send="handleSend"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { chatStreamApi } from '@/api/chat'
import { sessionApi } from '@/api/conversation'
import ChatHeader from '@/views/Home/components/ChatHeader.vue'
import MessageContent from '@/views/Home/components/MessageContent.vue'
import ChatBottom from '@/views/Home/components/ChatBottom.vue'

export interface Message {
  role: 'user' | 'assistant'
  content: string
  isThinking: boolean
  sessionId?: string
  createdAt?: string
}

const route = useRoute()
const router = useRouter()
const messageContentRef = ref<InstanceType<typeof import('@/views/Home/components/MessageContent.vue').default> | null>(null)

// 会话ID
const sessionId = ref<string>('')

// 消息列表
const messages = ref<Message[]>([
  {
    role: 'assistant',
    content: '欢迎您，我是您的制造业智能客服助手小智，有什么能帮助您的呢',
    isThinking: false
  }
])

const isStreaming = ref(false)

// 助手消息索引
let assistantIndex = -1

// 初始化 - 获取 session_id
onMounted(async () => {
  const idParam = route.query.id
  
  if (!idParam) {
    ElMessage.error('缺少用户ID参数')
    await router.push('/notUser')
    return
  }
  
  const userId = parseInt(idParam as string)
  if (isNaN(userId)) {
    ElMessage.error('无效的用户ID')
    await router.push('/notUser')
    return
  }
  
  try {
    const res = await sessionApi.getSessionIdById(userId)
    sessionId.value = res.session_id
    
    // 加载历史记录
    await loadHistory(res.session_id)
  } catch (error) {
    console.error('获取会话失败:', error)
    ElMessage.error('获取会话失败')
  }
})

// 加载历史记录
const loadHistory = async (sid: string) => {
  try {
    const res = await sessionApi.getHistory(sid, 20)

    if (res.history && res.history.length > 0) {
      // 数据库返回的是按 created_at DESC，所以需要 reverse 变成正序
      const reversed = [...res.history].reverse()

      reversed.forEach(item => {
        // 添加用户消息
        if (item.user_message) {
          messages.value.push({
            role: 'user',
            content: item.user_message,
            isThinking: false,
            sessionId: sid,
            createdAt: item.created_at
          })
        }
        // 添加 AI 回复
        if (item.ai_response) {
          messages.value.push({
            role: 'assistant',
            content: item.ai_response,
            isThinking: false,
            sessionId: sid,
            createdAt: item.created_at
          })
        }
      })
    }
  } catch (error) {
    console.error('加载历史记录失败:', error)
  }
}

// 清空对话记录
const handleClearConversation = async () => {
  if (!sessionId.value) {
    ElMessage.warning('会话未初始化')
    return
  }

  try {
    await ElMessageBox.confirm(
      '确定要清空所有对话记录吗？此操作不可恢复。',
      '清空对话',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    // 调用后端API清空对话记录
    await sessionApi.clearConversation(sessionId.value)

    // 清空前端消息列表，只保留欢迎语
    messages.value = [
      {
        role: 'assistant',
        content: '对话记录已清空，欢迎继续提问！',
        isThinking: false
      }
    ]

    ElMessage.success('对话记录已清空')
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('清空对话失败:', error)
      ElMessage.error('清空对话失败')
    }
  }
}

// 发送消息（流式）
const handleSend = (question: string) => {
  if (!sessionId.value) {
    ElMessage.warning('会话未初始化，请刷新页面')
    return
  }

  if (isStreaming.value) {
    ElMessage.warning('正在生成中，请稍候...')
    return
  }

  // 添加用户消息
  messages.value.push({
    role: 'user',
    content: question,
    isThinking: false,
    sessionId: sessionId.value,
    createdAt: new Date().toISOString()
  })

  // 点击发送时自动回到底部
  messageContentRef.value?.scrollToBottom()

  isStreaming.value = true

  // 记录助手消息的位置
  assistantIndex = messages.value.length

  // 创建空的助手消息
  messages.value.push({
    role: 'assistant',
    content: '',
    isThinking: true,
    sessionId: sessionId.value
  })

  let fullContent = ''

  // 使用流式 API
  chatStreamApi.send(
    { 
      question,
      sessionId: sessionId.value 
    },
    // 收到数据块
    (chunk) => {
      if (chunk.content) {
        if (!fullContent) {
          messages.value[assistantIndex] = {
            role: 'assistant',
            content: chunk.content,
            isThinking: false,
            sessionId: sessionId.value
          }
        } else {
          const currentMsg = messages.value[assistantIndex]
          if (currentMsg) {
            messages.value[assistantIndex] = {
              role: currentMsg.role || 'assistant',
              content: (currentMsg.content || '') + chunk.content,
              isThinking: currentMsg.isThinking ?? false,
              sessionId: sessionId.value
            }
          }
        }
        fullContent += chunk.content
      }
      if (chunk.done) {
        messages.value[assistantIndex] = {
          role: 'assistant',
          content: fullContent,
          isThinking: false,
          sessionId: sessionId.value
        }
        isStreaming.value = false
      }
      if (chunk.error) {
        messages.value[assistantIndex] = {
          role: 'assistant',
          content: `错误: ${chunk.error}`,
          isThinking: false,
          sessionId: sessionId.value
        }
        isStreaming.value = false
        ElMessage.error('生成出错')
      }
    },
    // 错误回调
    (error) => {
      messages.value[assistantIndex] = {
        role: 'assistant',
        content: '抱歉，服务暂时不可用，请稍后再试。',
        isThinking: false,
        sessionId: sessionId.value
      }
      isStreaming.value = false
      ElMessage.error('请求失败: ' + error.message)
    }
  )
}
</script>

<style scoped>
.home {
  width: 100%;
  height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20px;
  position: relative;
  z-index: 1;
}

.chat-container {
  position: relative;
  width: 100%;
  max-width: 780px;
  height: 100%;
  max-height: calc(100vh - 40px);
  background: rgba(255, 255, 255, 0.92);
  backdrop-filter: blur(30px);
  -webkit-backdrop-filter: blur(30px);
  border-radius: 24px;
  box-shadow:
    0 25px 50px -12px rgba(0, 0, 0, 0.15),
    0 12px 24px -8px rgba(102, 126, 234, 0.1),
    inset 0 0 0 1px rgba(255, 255, 255, 0.8);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

/* 装饰背景 */
.chat-decoration {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 200px;
  background: linear-gradient(180deg, 
    rgba(102, 126, 234, 0.08) 0%, 
    rgba(118, 75, 162, 0.05) 50%,
    transparent 100%);
  pointer-events: none;
  z-index: 0;
}

/* 响应式适配 */
@media (max-width: 768px) {
  .home {
    padding: 0;
  }

  .chat-container {
    max-width: 100%;
    max-height: 100vh;
    border-radius: 0;
  }
}

@media (min-width: 769px) and (max-width: 1024px) {
  .chat-container {
    max-width: 780px;
  }
}

/* 大屏幕居中显示 */
@media (min-width: 1400px) {
  .chat-container {
    max-width: 780px;
  }
}
</style>
