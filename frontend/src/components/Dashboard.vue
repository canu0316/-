<template>
  <div class="dashboard">
    <header class="header">
      <h1>后端项目管理平台</h1>
      <div class="user-info">
        <span>欢迎，{{ user.name }} ({{ user.role === 'leader' ? '团队领导' : '团队成员' }})</span>
        <button @click="testJWT" class="test-btn">测试JWT</button>
        <button @click="logout" class="logout-btn">退出登录</button>
      </div>
    </header>
    
    <main class="main-content">
      <div class="stats-section">
        <h2>项目概览</h2>
        <div class="stats-grid">
          <div class="stat-card">
            <h3>项目总数</h3>
            <div class="stat-number">{{ stats.totalProjects }}</div>
          </div>
          <div class="stat-card">
            <h3>任务总数</h3>
            <div class="stat-number">{{ stats.totalTasks }}</div>
          </div>
          <div class="stat-card">
            <h3>未开始</h3>
            <div class="stat-number pending">{{ stats.pendingTasks }}</div>
          </div>
          <div class="stat-card">
            <h3>进行中</h3>
            <div class="stat-number in-progress">{{ stats.inProgressTasks }}</div>
          </div>
          <div class="stat-card">
            <h3>已完成</h3>
            <div class="stat-number completed">{{ stats.completedTasks }}</div>
          </div>
        </div>
      </div>
      
      <div class="team-section">
        <div class="section-header">
          <h2>团队成员</h2>
          <button 
            v-if="user.role === 'leader'" 
            class="add-member-btn" 
            @click="showAddMemberModal = true"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M12 5V19" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M5 12H19" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
            添加成员
          </button>
        </div>
        <div class="team-grid">
          <div 
            v-for="member in teamMembers" 
            :key="member.id" 
            class="member-card"
          >
            <div class="member-content" @click="viewMemberDetails(member)">
              <div class="member-avatar">
                {{ member.name.charAt(0) }}
              </div>
              <div class="member-info">
                <h3>{{ member.name }}</h3>
                <p>{{ member.role === 'leader' ? '团队领导' : '团队成员' }}</p>
              </div>
            </div>
            <div class="member-actions" v-if="user.role === 'leader'">
              <button 
                class="delete-btn" 
                @click="deleteUser(member)"
                :title="member.id === user.id ? '删除自己的账户' : '删除用户'"
              >
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                  <path d="M3 6H5H21" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                  <path d="M8 6V4C8 3.46957 8.21071 2.96086 8.58579 2.58579C8.96086 2.21071 9.46957 2 10 2H14C14.5304 2 15.0391 2.21071 15.4142 2.58579C15.7893 2.96086 16 3.46957 16 4V6M19 6V20C19 20.5304 18.7893 21.0391 18.4142 21.4142C18.0391 21.7893 17.5304 22 17 22H7C6.46957 22 5.96086 21.7893 5.58579 21.4142C5.21071 21.0391 5 20.5304 5 20V6H19Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                  <path d="M10 11V17" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                  <path d="M14 11V17" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
              </button>
            </div>
          </div>
        </div>
      </div>
      
      <div class="quick-actions">
        <h2>快速操作</h2>
        <div class="actions-grid">
          <button class="action-btn" @click="navigateTo('project-management')">
            <span class="action-icon">📁</span>
            项目管理
          </button>
          <button class="action-btn" @click="navigateTo('kanban')">
            <span class="action-icon">📋</span>
            看板视图
          </button>
          <button class="action-btn" @click="navigateTo('timeline')">
            <span class="action-icon">📈</span>
            时间轴
          </button>
          <button class="action-btn" @click="navigateTo('reports')" v-if="user.role === 'leader'">
            <span class="action-icon">📊</span>
            生成周报
          </button>
        </div>
      </div>
    </main>
    
    <!-- 添加成员弹窗 -->
    <div v-if="showAddMemberModal" class="modal-overlay" @click="closeAddMemberModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>添加团队成员</h3>
          <button class="close-btn" @click="closeAddMemberModal">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M18 6L6 18" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M6 6L18 18" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </button>
        </div>
        <form @submit.prevent="addMember" class="member-form">
          <div class="form-group">
            <label for="username">用户名</label>
            <input 
              type="text" 
              id="username" 
              v-model="memberForm.username" 
              required 
              placeholder="请输入用户名"
            >
          </div>

          <div class="form-group">
            <label for="password">密码</label>
            <input 
              type="password" 
              id="password" 
              v-model="memberForm.password" 
              required 
              placeholder="请输入密码"
            >
          </div>
          <div class="form-group">
            <label for="role">角色</label>
            <select id="role" v-model="memberForm.role">
              <option value="member">团队成员</option>
              <option value="leader">团队领导</option>
            </select>
          </div>
          <div class="form-actions">
            <button type="button" class="cancel-btn" @click="closeAddMemberModal">取消</button>
            <button type="submit" class="submit-btn">添加成员</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'Dashboard',
  props: {
    user: {
      type: Object,
      required: true
    }
  },
  data() {
    return {
      stats: {
        totalProjects: 0,
        totalTasks: 0,
        pendingTasks: 0,
        inProgressTasks: 0,
        completedTasks: 0
      },
      teamMembers: [],
      showAddMemberModal: false,
      memberForm: {
        username: '',
        password: '',
        role: 'member'
      }
    }
  },
  async mounted() {
    await this.loadDashboardData()
  },
  methods: {
    async loadDashboardData() {
      try {
        // 获取统计数据
        const response = await axios.get('/api/stats')
        const data = response.data
        
        this.stats = {
          totalProjects: data.totalProjects,
          totalTasks: data.totalTasks,
          pendingTasks: data.pendingTasks,
          inProgressTasks: data.inProgressTasks,
          completedTasks: data.completedTasks
        }
        
        this.teamMembers = data.teamMembers
        
      } catch (error) {
        console.error('加载仪表盘数据失败:', error)
        // 如果API调用失败，使用默认数据
        this.stats = {
          totalProjects: 0,
          totalTasks: 0,
          pendingTasks: 0,
          inProgressTasks: 0,
          completedTasks: 0
        }
        this.teamMembers = []
      }
    },
    
    viewMemberDetails(member) {
      // 跳转到成员详情页面
      this.$emit('navigate', 'member-details', { memberId: member.id })
    },
    
    navigateTo(page) {
      this.$emit('navigate', page)
    },
    
    async testJWT() {
      try {
        const response = await axios.get('/api/test-jwt')
        alert('JWT测试成功: ' + response.data.message + ', 用户ID: ' + response.data.user_id)
      } catch (error) {
        console.error('JWT测试失败:', error)
        alert('JWT测试失败: ' + (error.response?.data?.error || error.message))
      }
    },
    
    closeAddMemberModal() {
      this.showAddMemberModal = false
      this.memberForm = {
        username: '',
        password: '',
        role: 'member'
      }
    },
    
    async addMember() {
      try {
        const response = await axios.post('/api/users', this.memberForm)
        alert('成员添加成功')
        this.closeAddMemberModal()
        // 重新加载数据
        await this.loadDashboardData()
      } catch (error) {
        console.error('添加成员失败:', error)
        alert('添加成员失败: ' + (error.response?.data?.error || error.message))
      }
    },
    
    async deleteUser(member) {
      if (confirm(`确定要删除用户 "${member.name}" 吗？\n\n注意：删除后该用户的所有数据将转移给您，分配给该用户的任务将变为未分配状态。`)) {
        try {
          await axios.delete(`/api/users/${member.id}`)
          alert('用户删除成功')
          // 重新加载数据
          await this.loadDashboardData()
        } catch (error) {
          console.error('删除用户失败:', error)
          alert('删除用户失败: ' + (error.response?.data?.error || error.message))
        }
      }
    },
    
    logout() {
      localStorage.removeItem('access_token')
      localStorage.removeItem('user')
      this.$emit('logout')
    }
  }
}
</script>

<style scoped>
.dashboard {
  min-height: 100vh;
  background: #f5f5f5;
}

.header {
  background: white;
  padding: 20px 40px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header h1 {
  color: #333;
  margin: 0;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 20px;
}

.logout-btn {
  padding: 8px 16px;
  background: #e53e3e;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  transition: background-color 0.3s;
}

.logout-btn:hover {
  background: #c53030;
}

.main-content {
  padding: 40px;
  max-width: 1200px;
  margin: 0 auto;
}

.stats-section, .team-section, .quick-actions {
  margin-bottom: 40px;
}

.stats-section h2, .team-section h2, .quick-actions h2 {
  color: #333;
  margin-bottom: 20px;
  font-size: 24px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
}

.stat-card {
  background: white;
  padding: 30px;
  border-radius: 10px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
  text-align: center;
}

.stat-card h3 {
  color: #666;
  margin: 0 0 15px 0;
  font-size: 16px;
  font-weight: 500;
}

.stat-number {
  font-size: 36px;
  font-weight: bold;
  color: #333;
}

.stat-number.pending {
  color: #ed8936;
}

.stat-number.in-progress {
  color: #3182ce;
}

.stat-number.completed {
  color: #38a169;
}

.team-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  gap: 20px;
}

.member-card {
  background: white;
  padding: 20px;
  border-radius: 10px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
  display: flex;
  align-items: center;
  justify-content: space-between;
  transition: transform 0.2s, box-shadow 0.2s;
  position: relative;
}

.member-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 20px rgba(0,0,0,0.15);
}

.member-content {
  display: flex;
  align-items: center;
  cursor: pointer;
  flex: 1;
}

.member-actions {
  margin-left: 15px;
}

.delete-btn {
  background: linear-gradient(135deg, #ff6b6b, #ee5a52);
  color: white;
  border: none;
  border-radius: 8px;
  width: 36px;
  height: 36px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(255, 107, 107, 0.3);
  position: relative;
  overflow: hidden;
}

.delete-btn::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
  transition: left 0.5s;
}

.delete-btn:hover {
  background: linear-gradient(135deg, #ff5252, #d32f2f);
  transform: translateY(-2px);
  box-shadow: 0 4px 16px rgba(255, 107, 107, 0.4);
}

.delete-btn:hover::before {
  left: 100%;
}

.delete-btn:active {
  transform: translateY(0);
  box-shadow: 0 2px 8px rgba(255, 107, 107, 0.3);
}

.delete-btn svg {
  transition: all 0.2s ease;
}

.delete-btn:hover svg {
  transform: scale(1.1);
}

.member-avatar {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  background: #667eea;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  font-weight: bold;
  margin-right: 15px;
}

.member-info h3 {
  margin: 0 0 5px 0;
  color: #333;
}

.member-info p {
  margin: 0;
  color: #666;
  font-size: 14px;
}

.actions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
}

.action-btn {
  background: white;
  border: 2px solid #667eea;
  border-radius: 10px;
  padding: 30px;
  cursor: pointer;
  transition: all 0.3s;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  font-size: 16px;
  color: #667eea;
}

.action-btn:hover {
  background: #667eea;
  color: white;
  transform: translateY(-2px);
}

.action-icon {
  font-size: 32px;
}

/* 团队成员部分样式 */
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.add-member-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  padding: 10px 16px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);
}

.add-member-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
}

.add-member-btn:active {
  transform: translateY(0);
}

/* 弹窗样式 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 12px;
  padding: 0;
  width: 90%;
  max-width: 500px;
  max-height: 90vh;
  overflow-y: auto;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  border-bottom: 1px solid #eee;
}

.modal-header h3 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: #333;
}

.close-btn {
  background: none;
  border: none;
  cursor: pointer;
  padding: 4px;
  border-radius: 4px;
  color: #666;
  transition: all 0.2s ease;
}

.close-btn:hover {
  background: #f5f5f5;
  color: #333;
}

.member-form {
  padding: 24px;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 6px;
  font-weight: 500;
  color: #333;
  font-size: 14px;
}

.form-group input,
.form-group select {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 14px;
  transition: border-color 0.2s ease;
  box-sizing: border-box;
}

.form-group input:focus,
.form-group select:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.form-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
  margin-top: 24px;
}

.cancel-btn {
  padding: 10px 20px;
  border: 1px solid #ddd;
  background: white;
  color: #666;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.2s ease;
}

.cancel-btn:hover {
  background: #f5f5f5;
  border-color: #ccc;
}

.submit-btn {
  padding: 10px 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.2s ease;
}

.submit-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.submit-btn:active {
  transform: translateY(0);
}
</style>