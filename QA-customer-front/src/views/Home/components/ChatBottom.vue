<template>
  <div class="input-area">
    <div class="input-wrapper">
      <textarea
        v-model="inputText"
        :placeholder="placeholder"
        :disabled="disabled"
        rows="1"
        @keydown.enter.exact.prevent="handleSend"
      ></textarea>
    </div>
    <button
      class="send-btn"
      :class="{ active: inputText.trim(), loading: disabled }"
      :disabled="!inputText.trim() || disabled"
      @click="handleSend"
    >
      <svg v-if="!disabled" class="send-icon" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M22 2L11 13" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M22 2L15 22L11 13L2 9L22 2Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
      <span v-else class="loading-spinner"></span>
    </button>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const props = withDefaults(
  defineProps<{
    placeholder?: string
    disabled?: boolean
  }>(),
  {
    placeholder: '输入消息...',
    disabled: false
  }
)

const emit = defineEmits<{
  send: [text: string]
}>()

const inputText = ref('')

const handleSend = () => {
  if (!inputText.value.trim() || props.disabled) return
  emit('send', inputText.value.trim())
  inputText.value = ''
}
</script>

<style scoped>
.input-area {
  padding: 12px 20px 20px;
  border-top: 1px solid rgba(0, 0, 0, 0.06);
  display: flex;
  align-items: flex-end;
  gap: 10px;
  background: rgba(255, 255, 255, 0.5);
  flex-shrink: 0;
}

.input-wrapper {
  flex: 1;
  position: relative;
  background: #fff;
  border: 1.5px solid #e4e7ed;
  border-radius: 20px;
  transition: all 0.2s ease;
  overflow: hidden;
}

.input-wrapper:focus-within {
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.input-wrapper textarea {
  width: 100%;
  border: none;
  outline: none;
  resize: none;
  padding: 10px 16px;
  font-size: 14px;
  line-height: 1.5;
  background: transparent;
  color: #303133;
  min-height: 42px;
  max-height: 150px;
  font-family: inherit;
}

.input-wrapper textarea::placeholder {
  color: #c0c4cc;
}

.input-wrapper textarea:disabled {
  background: #f5f7fa;
  color: #909399;
  cursor: not-allowed;
}

.send-btn {
  width: 42px;
  height: 42px;
  border-radius: 50%;
  border: none;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: all 0.3s ease;
  opacity: 0.4;
  pointer-events: none;
  box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);
  margin-bottom: 2px;
}

.send-btn.active {
  opacity: 1;
  pointer-events: auto;
}

.send-btn.active:hover {
  transform: scale(1.05);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.send-btn.active:active {
  transform: scale(0.95);
}

.send-btn.loading {
  opacity: 0.7;
  pointer-events: none;
}

.send-btn svg {
  width: 20px;
  height: 20px;
}

.loading-spinner {
  width: 18px;
  height: 18px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

@media (max-width: 768px) {
  .input-area {
    padding: 12px 16px 16px;
  }

  .send-btn {
    height: auto;
    padding: 12px 16px;
    border-radius: 10px;
  }
}
</style>
