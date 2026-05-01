<template>
  <div class="user-message">
    <div class="message-bubble">
      {{ content }}
    </div>
    <div class="message-avatar">
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="12" cy="12" r="10" fill="#409eff" />
        <circle cx="12" cy="9" r="3" fill="white" />
        <path d="M6 19C6 15.6863 8.68629 13 12 13C15.3137 13 18 15.6863 18 19" stroke="white" stroke-width="1.5" stroke-linecap="round" />
      </svg>
    </div>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  content: string
}>()
</script>

<style scoped>
.user-message {
  display: flex;
  align-items: flex-start;
  justify-content: flex-end;
  gap: 10px;
  margin-bottom: 20px;
}

.message-bubble {
  max-width: 75%;
  min-width: 60px;
  max-height: 70vh;
  overflow-y: auto;
  padding: 14px 18px;
  border-radius: 16px;
  border-bottom-right-radius: 4px;
  line-height: 1.7;
  font-size: 14px;
  word-break: break-word;
  overflow-wrap: break-word;
  white-space: pre-wrap;
  background: linear-gradient(135deg, #409eff 0%, #337ecc 100%);
  color: white;
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.3);
}

.message-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  overflow: hidden;
  flex-shrink: 0;
  background: rgba(64, 158, 255, 0.1);
}

.message-avatar svg {
  width: 100%;
  height: 100%;
}

@media (max-width: 480px) {
  .message-bubble {
    max-width: 85%;
    padding: 10px 14px;
    font-size: 13px;
  }

  .message-avatar {
    width: 30px;
    height: 30px;
  }
}
</style>
