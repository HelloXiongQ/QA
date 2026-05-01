import { createRouter, createWebHistory } from 'vue-router'
import Home from '@/views/Home/index.vue'
import NotUser from '@/views/NotUser/index.vue'

const router = createRouter({
  history: createWebHistory('/'),
  routes: [
    {
      path: '/',
      redirect: '/notUser'
    },
    {
      path: '/customer',
      name: 'customer',
      component: Home
    },
    {
      path: '/notUser',
      name: 'notUser',
      component: NotUser
    }
  ]
})

export default router
