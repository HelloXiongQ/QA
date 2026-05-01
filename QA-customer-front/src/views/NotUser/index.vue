<template>
  <div class="not-user">
    <div class="error-container">
      <div class="error-icon">
        <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M12 2C6.48 2 2 6.48 2 12C2 17.52 6.48 22 12 22C17.52 22 22 17.52 22 12C22 6.48 17.52 2 12 2ZM13 17H11V15H13V17ZM13 13H11V7H13V13Z" fill="currentColor"/>
        </svg>
      </div>
      <h1>访问受限</h1>
      <p>未提供有效的用户标识</p>
      <div class="error-tips">
        <p class="tip-title">正确的访问方式：</p>
        <code>http://localhost:5173/customer?id=用户ID</code>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
</script>

<style scoped>
.not-user {
  width: 100%;
  height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: linear-gradient(135deg, rgba(245, 247, 250, 1) 0%, rgba(228, 232, 240, 1) 100%);
  position: relative;
  z-index: 1;
}

.error-container {
  text-align: center;
  padding: 60px 40px;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 24px;
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.1);
  max-width: 500px;
}

.error-icon {
  width: 80px;
  height: 80px;
  margin: 0 auto 24px;
  color: #f56c6c;
}

.error-icon svg {
  width: 100%;
  height: 100%;
}

h1 {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 12px;
}

p {
  font-size: 16px;
  color: #606266;
  margin: 0;
}

.error-tips {
  margin-top: 32px;
  padding: 20px;
  background: #f5f7fa;
  border-radius: 12px;
  text-align: left;
}

.tip-title {
  font-size: 14px;
  color: #606266;
  margin-bottom: 8px;
}

code {
  display: block;
  font-family: 'Monaco', 'Menlo', monospace;
  font-size: 13px;
  color: #667eea;
  background: #fff;
  padding: 12px 16px;
  border-radius: 8px;
  word-break: break-all;
}
</style>
