<template>
  <div class="login-container">
    <div class="login-card">
      <h1>中东后端运营项目管理平台</h1>
      <p class="subtitle">登录系统</p>
      
      <form @submit.prevent="handleLogin" class="login-form">
        <div class="form-group">
          <label for="username">用户名</label>
          <input 
            type="text" 
            id="username" 
            v-model="loginForm.username" 
            required 
            :disabled="loading"
            placeholder="请输入用户名"
          />
        </div>
        
        <div class="form-group">
          <label for="password">密码</label>
          <input 
            type="password" 
            id="password" 
            v-model="loginForm.password" 
            required 
            :disabled="loading"
            placeholder="请输入密码"
          />
        </div>
        
        <button type="submit" :disabled="loading" class="login-btn">
          {{ loading ? '登录中...' : '登录' }}
        </button>
      </form>
      
      <div v-if="error" class="error-message">
        {{ error }}
      </div>
      
      <div class="register-section">
        <p>还没有账号？</p>
        <button @click="showRegister = !showRegister" class="toggle-btn">
          {{ showRegister ? '返回登录' : '注册新账号' }}
        </button>
      </div>
      
      <!-- 注册表单 -->
      <div v-if="showRegister" class="register-form">
        <h2>注册新账号</h2>
        <form @submit.prevent="handleRegister">
          <div class="form-group">
            <label for="reg-username">用户名</label>
            <input 
              type="text" 
              id="reg-username" 
              v-model="registerForm.username" 
              required 
              :disabled="loading"
              placeholder="请输入用户名"
            />
          </div>
          
          <div class="form-group">
            <label for="reg-name">姓名</label>
            <input 
              type="text" 
              id="reg-name" 
              v-model="registerForm.name" 
              required 
              :disabled="loading"
              placeholder="请输入真实姓名"
            />
          </div>
          
          <div class="form-group">
            <label for="reg-password">密码</label>
            <input 
              type="password" 
              id="reg-password" 
              v-model="registerForm.password" 
              required 
              :disabled="loading"
              placeholder="请输入密码"
            />
          </div>
          
          <div class="form-group">
            <label for="role">角色</label>
            <select id="role" v-model="registerForm.role" :disabled="loading">
              <option value="member">团队成员</option>
              <option value="leader">团队领导</option>
            </select>
          </div>
          
          <button type="submit" :disabled="loading" class="register-btn">
            {{ loading ? '注册中...' : '注册' }}
          </button>
        </form>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'LoginPage',
  data() {
    return {
      showRegister: false,
      loading: false,
      error: null,
      loginForm: {
        username: '',
        password: ''
      },
      registerForm: {
        username: '',
        name: '',
        password: '',
        role: 'member'
      }
    }
  },
  methods: {
    async handleLogin() {
      this.loading = true
      this.error = null
      
      try {
        const response = await axios.post('/api/login', this.loginForm)
        
        // 保存用户信息和token
        localStorage.setItem('access_token', response.data.access_token)
        localStorage.setItem('user', JSON.stringify(response.data.user))
        
        // 跳转到主页
        this.$emit('login-success', response.data)
        
      } catch (err) {
        this.error = err.response?.data?.error || '登录失败，请重试'
      } finally {
        this.loading = false
      }
    },
    
    async handleRegister() {
      this.loading = true
      this.error = null
      
      try {
        const response = await axios.post('/api/register', this.registerForm)
        
        // 注册成功后自动登录
        this.loginForm.username = this.registerForm.username
        this.loginForm.password = this.registerForm.password
        this.showRegister = false
        
        // 清空注册表单
        this.registerForm = {
          username: '',
          name: '',
          password: '',
          role: 'member'
        }
        
        // 自动登录
        await this.handleLogin()
        
      } catch (err) {
        this.error = err.response?.data?.error || '注册失败，请重试'
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style scoped>
.login-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.login-card {
  background: white;
  border-radius: 10px;
  padding: 40px;
  box-shadow: 0 15px 35px rgba(0, 0, 0, 0.1);
  width: 100%;
  max-width: 400px;
}

h1 {
  text-align: center;
  color: #333;
  margin-bottom: 10px;
  font-size: 28px;
}

.subtitle {
  text-align: center;
  color: #666;
  margin-bottom: 30px;
  font-size: 14px;
}

.form-group {
  margin-bottom: 20px;
}

label {
  display: block;
  margin-bottom: 5px;
  color: #555;
  font-weight: 500;
}

input, select {
  width: 100%;
  padding: 12px;
  border: 2px solid #ddd;
  border-radius: 6px;
  font-size: 16px;
  transition: border-color 0.3s;
  box-sizing: border-box;
}

input:focus, select:focus {
  outline: none;
  border-color: #667eea;
}

.login-btn, .register-btn {
  width: 100%;
  padding: 12px;
  background: #667eea;
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 16px;
  cursor: pointer;
  transition: background-color 0.3s;
}

.login-btn:hover, .register-btn:hover {
  background: #5a67d8;
}

.login-btn:disabled, .register-btn:disabled {
  background: #ccc;
  cursor: not-allowed;
}

.error-message {
  color: #e53e3e;
  text-align: center;
  margin-top: 15px;
  padding: 10px;
  background: #fed7d7;
  border-radius: 6px;
}

.register-section {
  text-align: center;
  margin-top: 30px;
  padding-top: 20px;
  border-top: 1px solid #eee;
}

.toggle-btn {
  background: none;
  border: none;
  color: #667eea;
  cursor: pointer;
  text-decoration: underline;
  font-size: 14px;
}

.register-form {
  margin-top: 30px;
  padding-top: 20px;
  border-top: 1px solid #eee;
}

.register-form h2 {
  text-align: center;
  color: #333;
  margin-bottom: 20px;
  font-size: 20px;
}
</style>