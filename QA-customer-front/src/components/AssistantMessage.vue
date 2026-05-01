<template>
  <div class="assistant-message">
    <div class="message-avatar">
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M12 2C6.48 2 2 6.48 2 12C2 17.52 6.48 22 12 22C17.52 22 22 17.52 22 12C22 6.48 17.52 2 12 2Z" fill="url(#grad)" />
        <path d="M8 10C8 9.44772 8.44772 9 9 9C9.55228 9 10 9.44772 10 10C10 10.5523 9.55228 11 9 11C8.44772 11 8 10.5523 8 10Z" fill="white" />
        <path d="M14 10C14 9.44772 14.4477 9 15 9C15.5523 9 16 9.44772 16 10C16 10.5523 15.5523 11 15 11C14.4477 11 14 10.5523 14 10Z" fill="white" />
        <path d="M8 14C8 14 9.5 16 12 16C14.5 16 16 14 16 14" stroke="white" stroke-width="1.5" stroke-linecap="round" />
        <defs>
          <linearGradient id="grad" x1="2" y1="2" x2="22" y2="22">
            <stop stop-color="#667eea" />
            <stop offset="1" stop-color="#764ba2" />
          </linearGradient>
        </defs>
      </svg>
    </div>

    <!-- 思考中的加载状态 -->
    <div v-if="isThinking" class="thinking-container">
      <span class="thinking-dot"></span>
      <span class="thinking-dot"></span>
      <span class="thinking-dot"></span>
    </div>

    <!-- Markdown 内容 -->
    <div v-else class="markdown-body" v-html="renderMarkdown(content)"></div>
  </div>
</template>

<script setup lang="ts">
import { renderMarkdown } from '@/utils/markdown'

defineProps<{
  content: string
  isThinking?: boolean
}>()
</script>

<style scoped>
.assistant-message {
  display: flex;
  align-items: flex-start;
  justify-content: flex-start;
  gap: 10px;
  margin-bottom: 20px;
}

.message-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  overflow: hidden;
  flex-shrink: 0;
  background: rgba(102, 126, 234, 0.1);
}

.message-avatar svg {
  width: 100%;
  height: 100%;
}

/* 思考中的加载状态 */
.thinking-container {
  display: flex;
  align-items: center;
  gap: 5px;
  padding: 16px 20px;
  background: #f0f2f5;
  border-radius: 16px;
  min-width: 80px;
}

.thinking-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #667eea;
  animation: thinkingPulse 1.4s infinite;
}

.thinking-dot:nth-child(2) {
  animation-delay: 0.2s;
}

.thinking-dot:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes thinkingPulse {
  0%, 100% {
    transform: scale(0.8);
    opacity: 0.4;
  }
  50% {
    transform: scale(1.2);
    opacity: 1;
  }
}

/* Markdown 内容 - 无气泡框 */
.markdown-body {
  max-width: 80%;
  line-height: 1.7;
  font-size: 14px;
  color: #303133;
}

/* Markdown 样式 */
.markdown-body :deep(*) {
  max-width: 100%;
  overflow-wrap: break-word;
}

.markdown-body :deep(p) {
  margin: 0 0 12px 0;
}

.markdown-body :deep(p:last-child) {
  margin-bottom: 0;
}

.markdown-body :deep(strong) {
  font-weight: 600;
}

.markdown-body :deep(ul),
.markdown-body :deep(ol) {
  margin: 8px 0;
  padding-left: 20px;
}

.markdown-body :deep(li) {
  margin: 4px 0;
}

.markdown-body :deep(code) {
  background: rgba(0, 0, 0, 0.06);
  padding: 2px 6px;
  border-radius: 4px;
  font-family: 'Fira Code', 'Consolas', monospace;
  font-size: 0.9em;
  word-break: break-all;
}

.markdown-body :deep(pre) {
  background: #282c34;
  border-radius: 8px;
  padding: 12px 16px;
  margin: 10px 0;
  overflow-x: auto;
  max-width: 100%;
}

.markdown-body :deep(pre code) {
  background: transparent;
  padding: 0;
  color: #abb2bf;
  font-size: 13px;
  line-height: 1.5;
}

.markdown-body :deep(blockquote) {
  border-left: 3px solid #667eea;
  margin: 10px 0;
  padding: 8px 16px;
  background: rgba(102, 126, 234, 0.08);
  border-radius: 0 8px 8px 0;
  color: #606266;
}

.markdown-body :deep(a) {
  color: #667eea;
  text-decoration: none;
  word-break: break-all;
}

.markdown-body :deep(a:hover) {
  text-decoration: underline;
}

.markdown-body :deep(h1),
.markdown-body :deep(h2),
.markdown-body :deep(h3),
.markdown-body :deep(h4) {
  margin: 12px 0 8px 0;
  font-weight: 600;
  line-height: 1.4;
}

.markdown-body :deep(h1) { font-size: 1.2em; }
.markdown-body :deep(h2) { font-size: 1.1em; }
.markdown-body :deep(h3) { font-size: 1em; }

.markdown-body :deep(table) {
  border-collapse: collapse;
  margin: 10px 0;
  width: 100%;
  display: block;
  overflow-x: auto;
}

.markdown-body :deep(th),
.markdown-body :deep(td) {
  border: 1px solid #e4e7ed;
  padding: 8px 12px;
  text-align: left;
  white-space: nowrap;
}

.markdown-body :deep(th) {
  background: #f5f7fa;
  font-weight: 600;
}

.markdown-body :deep(hr) {
  border: none;
  border-top: 1px solid #e4e7ed;
  margin: 16px 0;
}

/* 代码高亮样式 */
.markdown-body :deep(.hljs-keyword) { color: #c678dd; }
.markdown-body :deep(.hljs-string) { color: #98c379; }
.markdown-body :deep(.hljs-number) { color: #d19a66; }
.markdown-body :deep(.hljs-comment) { color: #5c6370; font-style: italic; }
.markdown-body :deep(.hljs-function) { color: #61afef; }
.markdown-body :deep(.hljs-built_in) { color: #e6c07b; }
.markdown-body :deep(.hljs-attr) { color: #d19a66; }
.markdown-body :deep(.hljs-selector-class) { color: #e6c07b; }
.markdown-body :deep(.hljs-selector-id) { color: #61afef; }
.markdown-body :deep(.hljs-title) { color: #61afef; }
.markdown-body :deep(.hljs-params) { color: #abb2bf; }
.markdown-body :deep(.hljs-literal) { color: #56b6c2; }
.markdown-body :deep(.hljs-type) { color: #e6c07b; }
.markdown-body :deep(.hljs-meta) { color: #61afef; }

@media (max-width: 480px) {
  .message-avatar {
    width: 30px;
    height: 30px;
  }

  .markdown-body {
    font-size: 13px;
  }
}
</style>
