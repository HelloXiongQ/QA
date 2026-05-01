<template>
  <div class="messages-wrapper">
    <div class="messages-container" ref="containerRef" @scroll="handleScroll">
      <div class="messages-list">
        <div v-for="(item, index) in formattedMessages" :key="item.id" class="message-item">
          <!-- 时间显示 -->
          <div v-if="item.showTime" class="message-time">
            {{ item.timeText }}
          </div>
          <!-- 消息内容 -->
          <UserMessage v-if="item.role === 'user'" :content="item.content" />
          <AssistantMessage
            v-else
            :content="item.content"
            :is-thinking="item.isThinking"
          />
        </div>
      </div>
    </div>

    <!-- 回到底部按钮 -->
    <transition name="fade">
      <div
        v-if="showScrollButton"
        class="scroll-bottom-btn"
        :class="{ 'is-loading': isStreaming }"
        @click="scrollToBottom"
      >
        <div v-if="isStreaming" class="loading-spinner">
          <svg viewBox="0 0 24 24" fill="none">
            <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2" stroke-dasharray="31.4 31.4" stroke-linecap="round"/>
          </svg>
        </div>
        <svg v-else class="down-arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M12 5v14M5 12l7 7 7-7" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </div>
    </transition>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, nextTick, onMounted } from 'vue'
import UserMessage from '@/components/UserMessage.vue'
import AssistantMessage from '@/components/AssistantMessage.vue'

export interface Message {
  role: 'user' | 'assistant'
  content: string
  isThinking: boolean
  createdAt?: string
}

const props = defineProps<{
  messages: Message[]
  isStreaming?: boolean
}>()

const containerRef = ref<HTMLElement>()
const showScrollButton = ref(false)
const isAtBottom = ref(true)

// 格式化消息，添加时间标记
const formattedMessages = computed(() => {
  return props.messages.map((msg, index) => {
    const showTime = msg.role === 'user' && shouldShowTime(index)
    return {
      ...msg,
      id: `${index}-${msg.role}`,
      showTime,
      timeText: showTime ? formatTime(msg.createdAt) : ''
    }
  })
})

const formatTime = (dateStr?: string) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const getTimeKey = (dateStr?: string) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return `${date.getFullYear()}-${date.getMonth()}-${date.getDate()}-${date.getHours()}-${date.getMinutes()}`
}

const shouldShowTime = (index: number) => {
  const msg = props.messages[index]
  if (!msg.createdAt || msg.role !== 'user') return false
  if (index === 0) return true
  for (let i = index - 1; i >= 0; i--) {
    const prevMsg = props.messages[i]
    if (prevMsg.role === 'user') {
      return getTimeKey(prevMsg.createdAt) !== getTimeKey(msg.createdAt)
    }
  }
  return true
}

// 检测是否在底部（滚动距离底部小于100px）
const checkIfAtBottom = () => {
  if (!containerRef.value) return true
  const { scrollTop, scrollHeight, clientHeight } = containerRef.value
  const distanceToBottom = scrollHeight - scrollTop - clientHeight
  isAtBottom.value = distanceToBottom < 100
  showScrollButton.value = distanceToBottom > 200
}

// 滚动事件处理
const handleScroll = () => {
  checkIfAtBottom()
}

// 滚动到底部
const scrollToBottom = async () => {
  await nextTick()
  if (containerRef.value) {
    containerRef.value.scrollTo({
      top: containerRef.value.scrollHeight,
      behavior: 'smooth'
    })
    showScrollButton.value = false
    isAtBottom.value = true
  }
}

// 监听消息变化 - 如果在底部则自动跟随滚动
watch(
  () => props.messages.length,
  () => {
    if (isAtBottom.value || props.isStreaming) {
      scrollToBottom()
    } else {
      showScrollButton.value = true
    }
  }
)

// 监听正在生成状态
watch(
  () => props.isStreaming,
  (streaming) => {
    if (streaming && isAtBottom.value) {
      scrollToBottom()
    }
  }
)

onMounted(() => {
  checkIfAtBottom()
})

// 暴露方法给父组件
defineExpose({
  scrollToBottom
})
</script>

<style scoped>
.messages-wrapper {
  position: relative;
  flex: 1;
  overflow: hidden;
}

.messages-container {
  height: 100%;
  overflow-y: auto;
  padding: 24px;
}

.messages-list {
  max-width: 800px;
  margin: 0 auto;
}

.message-item {
  padding: 4px 0;
}

.message-time {
  text-align: center;
  font-size: 12px;
  color: #909399;
  margin: 16px 0 8px;
}

/* 回到底部按钮 */
.scroll-bottom-btn {
  position: absolute;
  bottom: 20px;
  left: 50%;
  transform: translateX(-50%);
  width: 44px;
  height: 44px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
  transition: all 0.2s ease;
  z-index: 10;
}

.scroll-bottom-btn:hover {
  transform: translateX(-50%) scale(1.1);
  box-shadow: 0 6px 16px rgba(102, 126, 234, 0.5);
}

.scroll-bottom-btn:active {
  transform: translateX(-50%) scale(0.95);
}

.scroll-bottom-btn .down-arrow {
  width: 22px;
  height: 22px;
}

/* 旋转动画 */
.loading-spinner {
  width: 22px;
  height: 22px;
  animation: spin 1s linear infinite;
}

.loading-spinner svg {
  width: 100%;
  height: 100%;
}

@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

/* 过渡动画 */
.fade-enter-active,
.fade-leave-active {
  transition: all 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: translateX(-50%) translateY(20px);
}

/* 滚动条 */
.messages-container::-webkit-scrollbar {
  width: 6px;
}

.messages-container::-webkit-scrollbar-track {
  background: transparent;
}

.messages-container::-webkit-scrollbar-thumb {
  background: rgba(0, 0, 0, 0.12);
  border-radius: 3px;
}

.messages-container::-webkit-scrollbar-thumb:hover {
  background: rgba(0, 0, 0, 0.2);
}

@media (max-width: 480px) {
  .messages-container {
    padding: 16px;
  }

  .scroll-bottom-btn {
    bottom: 16px;
    width: 40px;
    height: 40px;
  }
}
</style>