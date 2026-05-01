<template>
  <header class="chat-header">
    <div class="header-left">
      <div class="avatar-wrapper">
        <svg class="bot-icon" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M12 2C6.48 2 2 6.48 2 12C2 17.52 6.48 22 12 22C17.52 22 22 17.52 22 12C22 6.48 17.52 2 12 2Z" fill="url(#gradient)" />
          <path d="M8 10C8 9.44772 8.44772 9 9 9C9.55228 9 10 9.44772 10 10C10 10.5523 9.55228 11 9 11C8.44772 11 8 10.5523 8 10Z" fill="white" />
          <path d="M14 10C14 9.44772 14.4477 9 15 9C15.5523 9 16 9.44772 16 10C16 10.5523 15.5523 11 15 11C14.4477 11 14 10.5523 14 10Z" fill="white" />
          <path d="M8 14C8 14 9.5 16 12 16C14.5 16 16 14 16 14" stroke="white" stroke-width="1.5" stroke-linecap="round" />
          <defs>
            <linearGradient id="gradient" x1="2" y1="2" x2="22" y2="22">
              <stop stop-color="#667eea" />
              <stop offset="1" stop-color="#764ba2" />
            </linearGradient>
          </defs>
        </svg>
      </div>
      <div class="header-info">
        <h1>{{ title }}</h1>
        <span class="status-dot"></span>
        <span class="status-text">{{ status }}</span>
      </div>
    </div>

    <div class="header-right">
      <el-tooltip content="清空对话记录" placement="bottom">
        <button class="delete-btn" @click.stop="$emit('clear')">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M3 6h18M8 6V4a2 2 0 012-2h4a2 2 0 012 2v2m3 0v14a2 2 0 01-2 2H7a2 2 0 01-2-2V6h14z"/>
            <path d="M10 11v6M14 11v6"/>
          </svg>
        </button>
      </el-tooltip>
    </div>
  </header>
</template>

<script setup lang="ts">
withDefaults(defineProps<{
  title?: string
  status?: string
}>(), {
  title: '智能客服助手',
  status: '在线'
})

defineEmits<{
  clear: []
}>()
</script>

<style scoped>
.chat-header {
  padding: 18px 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  flex-shrink: 0;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 14px;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.delete-btn {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  border: none;
  background: rgba(255, 255, 255, 0.15);
  color: white;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
}

.delete-btn:hover {
  background: rgba(255, 255, 255, 0.25);
  transform: scale(1.05);
}

.delete-btn:active {
  transform: scale(0.95);
}

.delete-btn svg {
  width: 18px;
  height: 18px;
}

.avatar-wrapper {
  width: 42px;
  height: 42px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.bot-icon {
  width: 32px;
  height: 32px;
}

.header-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.header-info h1 {
  font-size: 18px;
  font-weight: 600;
  letter-spacing: 0.5px;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #67c23a;
  box-shadow: 0 0 6px rgba(103, 194, 58, 0.6);
  animation: pulse 2s infinite;
}

.status-text {
  font-size: 12px;
  opacity: 0.85;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

@media (max-width: 480px) {
  .chat-header {
    padding: 14px 16px;
  }

  .header-info h1 {
    font-size: 16px;
  }
}
</style>
