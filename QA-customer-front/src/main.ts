import '@/assets/main.css'
import { createApp } from 'vue'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import VueVirtualScroller from 'vue-virtual-scroller'
import 'vue-virtual-scroller/dist/vue-virtual-scroller.css'
import { createPinia } from 'pinia'
import router from '@/router'
import App from '@/App.vue'

// 全局组件
import UserMessage from '@/components/UserMessage.vue'
import AssistantMessage from '@/components/AssistantMessage.vue'

const app = createApp(App)

app.use(ElementPlus)
app.use(VueVirtualScroller)
app.use(createPinia())
app.use(router)

// 注册全局组件
app.component('UserMessage', UserMessage)
app.component('AssistantMessage', AssistantMessage)

app.mount('#app')
