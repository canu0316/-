<template>
  <div id="app">
    <LoginPage 
      v-if="!isLoggedIn" 
      @login-success="handleLoginSuccess"
    />
    <Dashboard 
      v-else-if="currentPage === 'dashboard'" 
      :user="currentUser"
      @logout="handleLogout"
      @navigate="handleNavigation"
    />
    <ProjectManagement 
      v-else-if="currentPage === 'project-management'" 
      :user="currentUser"
      @navigate="handleNavigation"
    />
    <Timeline 
      v-else-if="currentPage === 'timeline'" 
      :user="currentUser"
      @navigate="handleNavigation"
    />
    <KanbanView 
      v-else-if="currentPage === 'kanban'" 
      :user="currentUser"
      @navigate="handleNavigation"
    />
    <Dashboard 
      v-else
      :user="currentUser"
      @logout="handleLogout"
      @navigate="handleNavigation"
    />
  </div>
</template>

<script>
import LoginPage from './components/LoginPage.vue'
import Dashboard from './components/Dashboard.vue'
import ProjectManagement from './components/ProjectManagement.vue'
import Timeline from './components/Timeline.vue'
import KanbanView from './components/KanbanView.vue'
import axios from 'axios'

export default {
  name: 'App',
  components: {
    LoginPage,
    Dashboard,
    ProjectManagement,
    Timeline,
    KanbanView
  },
  data() {
    return {
      isLoggedIn: false,
      currentUser: null,
      currentPage: 'dashboard'
    }
  },
  async mounted() {
    // 检查本地存储中是否有登录信息
    const token = localStorage.getItem('access_token')
    const user = localStorage.getItem('user')
    
    if (token && user) {
      try {
        // 验证token是否有效
        axios.defaults.headers.common['Authorization'] = `Bearer ${token}`
        const response = await axios.get('/api/user/profile')
        
        this.currentUser = response.data.user
        this.isLoggedIn = true
        this.currentPage = 'dashboard'
      } catch (error) {
        // token无效，清除本地存储
        console.log('Token验证失败，清除本地存储:', error.response?.data?.error)
        localStorage.removeItem('access_token')
        localStorage.removeItem('user')
        delete axios.defaults.headers.common['Authorization']
      }
    }
  },
  methods: {
    handleLoginSuccess(userData) {
      this.currentUser = userData.user
      this.isLoggedIn = true
      this.currentPage = 'dashboard'
      
      // 设置axios默认header
      axios.defaults.headers.common['Authorization'] = `Bearer ${userData.access_token}`
    },
    
    handleLogout() {
      this.isLoggedIn = false
      this.currentUser = null
      this.currentPage = 'dashboard'
      delete axios.defaults.headers.common['Authorization']
    },
    
    handleNavigation(page, params = {}) {
      // 处理页面导航逻辑
      console.log('导航到:', page, params)
      this.currentPage = page
      
      // 存储导航参数供子组件使用
      if (params && Object.keys(params).length > 0) {
        this.navigationParams = params
      } else {
        this.navigationParams = null
      }
    }
  }
}
</script>

<style>
#app {
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  color: #2c3e50;
  min-height: 100vh;
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  background: #f5f5f5;
}
</style>