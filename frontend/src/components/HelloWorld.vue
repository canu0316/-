<template>
  <div class="hello">
    <h1>{{ msg }}</h1>
    <div class="test-section">
      <h2>前后端连接测试</h2>
      <button @click="testBackendConnection" :disabled="loading">
        {{ loading ? '测试中...' : '测试后端连接' }}
      </button>
      <div v-if="response" class="response">
        <h3>后端响应:</h3>
        <pre>{{ JSON.stringify(response, null, 2) }}</pre>
      </div>
      <div v-if="error" class="error">
        <h3>错误信息:</h3>
        <p>{{ error }}</p>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'HelloWorld',
  data() {
    return {
      msg: '中东后端运营项目管理平台',
      loading: false,
      response: null,
      error: null
    }
  },
  methods: {
    async testBackendConnection() {
      this.loading = true
      this.response = null
      this.error = null
      
      try {
        const result = await axios.get('/api/hello')
        this.response = result.data
      } catch (err) {
        this.error = err.message || '连接失败'
        console.error('Backend connection error:', err)
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style scoped>
.hello {
  max-width: 600px;
  margin: 0 auto;
  padding: 20px;
}

.test-section {
  margin-top: 30px;
  padding: 20px;
  border: 1px solid #ddd;
  border-radius: 8px;
}

button {
  background-color: #42b883;
  color: white;
  border: none;
  padding: 10px 20px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 16px;
}

button:hover {
  background-color: #369870;
}

button:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

.response {
  margin-top: 20px;
  text-align: left;
}

.response pre {
  background-color: #f5f5f5;
  padding: 10px;
  border-radius: 4px;
  overflow-x: auto;
}

.error {
  margin-top: 20px;
  color: #e74c3c;
}
</style>