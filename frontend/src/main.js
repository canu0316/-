import { createApp } from 'vue'
import App from './App.vue'
import axios from 'axios'

// 设置axios基础配置
axios.defaults.baseURL = 'http://localhost:5001'

// 添加响应拦截器处理token过期
axios.interceptors.response.use(
  response => response,
  error => {
    if (error.response && error.response.status === 401) {
      // token过期或无效，清除本地存储
      localStorage.removeItem('access_token')
      localStorage.removeItem('user')
      delete axios.defaults.headers.common['Authorization']
      
      // 显示友好提示
      alert('登录已过期，请重新登录')
      
      // 刷新页面回到登录状态
      window.location.reload()
    }
    return Promise.reject(error)
  }
)

const app = createApp(App)
app.mount('#app')