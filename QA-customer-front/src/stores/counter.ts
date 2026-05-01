import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useChatStore = defineStore('chat', () => {
  const messages = ref<Array<{ role: 'user' | 'assistant'; content: string }>>([])
  const loading = ref(false)

  const addMessage = (role: 'user' | 'assistant', content: string) => {
    messages.value.push({ role, content })
  }

  const clearMessages = () => {
    messages.value = []
  }

  const setLoading = (value: boolean) => {
    loading.value = value
  }

  return {
    messages,
    loading,
    addMessage,
    clearMessages,
    setLoading
  }
})
