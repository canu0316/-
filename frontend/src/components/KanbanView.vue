<template>
  <div class="kanban-view">
    <header class="page-header">
      <div class="header-left">
        <button @click="$emit('navigate', 'dashboard')" class="back-btn">
          ← 返回仪表盘
        </button>
        <h1>看板视图</h1>
      </div>
    </header>
    
    <main class="main-content">
      <div class="kanban-board">
        <div 
          v-for="member in members" 
          :key="member.id" 
          class="member-column"
        >
          <div class="column-header">
            <div class="member-avatar">
              {{ member.name.charAt(0) }}
            </div>
            <div class="member-info">
              <h3>{{ member.name }}</h3>
              <p>{{ member.role === 'leader' ? '团队领导' : '团队成员' }}</p>
            </div>
            <div class="task-count">
              {{ getMemberTasks(member.id).length }} 个任务
            </div>
          </div>
          
          <div class="tasks-container">
            <div class="status-section" v-for="status in taskStatuses" :key="status.key">
              <div class="status-header">
                <span class="status-label" :class="status.key">{{ status.label }}</span>
                <span class="task-count-badge">{{ getTasksByMemberAndStatus(member.id, status.key).length }}</span>
              </div>
              
              <div class="task-cards">
                <div 
                  v-for="task in getTasksByMemberAndStatus(member.id, status.key)" 
                  :key="task.id"
                  class="task-card"
                  :class="task.priority"
                  @click="openTaskDetail(task)"
                >
                  <div class="task-header">
                    <h4>{{ task.title }}</h4>
                    <span class="priority-badge" :class="task.priority">{{ getPriorityLabel(task.priority) }}</span>
                  </div>
                  <p class="task-description">{{ task.description }}</p>
                  <div class="task-meta">
                    <span class="project-name">{{ getProjectName(task.project_id) }}</span>
                    <span class="due-date" v-if="task.due_date">{{ formatDate(task.due_date) }}</span>
                  </div>
                  <div class="task-actions">
                    <button 
                      v-if="status.key !== 'pending'"
                      @click.stop="updateTaskStatus(task.id, 'pending')"
                      class="status-btn pending"
                      title="移至待处理"
                    >📋</button>
                    <button 
                      v-if="status.key !== 'in_progress'"
                      @click.stop="updateTaskStatus(task.id, 'in_progress')"
                      class="status-btn in-progress"
                      title="移至进行中"
                    >🔄</button>
                    <button 
                      v-if="status.key !== 'completed'"
                      @click.stop="updateTaskStatus(task.id, 'completed')"
                      class="status-btn completed"
                      title="标记完成"
                    >✅</button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>
    
    <!-- 任务详情弹窗 -->
    <div v-if="selectedTask" class="modal-overlay" @click="closeTaskDetail">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>任务详情</h3>
          <button @click="closeTaskDetail" class="close-btn">×</button>
        </div>
        <div class="task-detail">
          <div class="detail-section">
            <label>任务标题</label>
            <p>{{ selectedTask.title }}</p>
          </div>
          <div class="detail-section">
            <label>任务描述</label>
            <p>{{ selectedTask.description }}</p>
          </div>
          <div class="detail-section">
            <label>所属项目</label>
            <p>{{ getProjectName(selectedTask.project_id) }}</p>
          </div>
          <div class="detail-section">
            <label>负责人</label>
            <p>{{ getMemberName(selectedTask.assigned_to) }}</p>
          </div>
          <div class="detail-section">
            <label>优先级</label>
            <span class="priority-badge" :class="selectedTask.priority">{{ getPriorityLabel(selectedTask.priority) }}</span>
          </div>
          <div class="detail-section">
            <label>状态</label>
            <span class="status-badge" :class="selectedTask.status">{{ getStatusLabel(selectedTask.status) }}</span>
          </div>
          <div class="detail-section" v-if="selectedTask.due_date">
            <label>截止日期</label>
            <p>{{ formatDate(selectedTask.due_date) }}</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'KanbanView',
  props: {
    user: {
      type: Object,
      required: true
    }
  },
  data() {
    return {
      members: [],
      tasks: [],
      projects: [],
      selectedTask: null,
      taskStatuses: [
        { key: 'pending', label: '待处理' },
        { key: 'in_progress', label: '进行中' },
        { key: 'completed', label: '已完成' }
      ]
    }
  },
  async mounted() {
    await this.loadData()
  },
  methods: {
    async loadData() {
      try {
        // 加载团队成员
        const membersResponse = await axios.get('/api/users')
        this.members = membersResponse.data
        
        // 加载所有任务
        const tasksResponse = await axios.get('/api/tasks')
        this.tasks = tasksResponse.data
        
        // 加载所有项目
        const projectsResponse = await axios.get('/api/projects')
        this.projects = projectsResponse.data
      } catch (error) {
        console.error('加载数据失败:', error)
        alert('加载数据失败，请刷新页面重试')
      }
    },
    
    getMemberTasks(memberId) {
      return this.tasks.filter(task => task.assigned_to === memberId)
    },
    
    getTasksByMemberAndStatus(memberId, status) {
      return this.tasks.filter(task => 
        task.assigned_to === memberId && task.status === status
      )
    },
    
    getProjectName(projectId) {
      const project = this.projects.find(p => p.id === projectId)
      return project ? project.name : '未知项目'
    },
    
    getMemberName(memberId) {
      const member = this.members.find(m => m.id === memberId)
      return member ? member.name : '未知成员'
    },
    
    getPriorityLabel(priority) {
      const labels = {
        low: '低',
        medium: '中',
        high: '高'
      }
      return labels[priority] || priority
    },
    
    getStatusLabel(status) {
      const labels = {
        pending: '待处理',
        in_progress: '进行中',
        completed: '已完成'
      }
      return labels[status] || status
    },
    
    formatDate(dateString) {
      if (!dateString) return ''
      const date = new Date(dateString)
      return date.toLocaleDateString('zh-CN')
    },
    
    async updateTaskStatus(taskId, newStatus) {
      try {
        await axios.put(`/api/tasks/${taskId}`, {
          status: newStatus
        })
        
        // 更新本地任务状态
        const task = this.tasks.find(t => t.id === taskId)
        if (task) {
          task.status = newStatus
        }
        
        alert('任务状态更新成功')
      } catch (error) {
        console.error('更新任务状态失败:', error)
        alert('更新任务状态失败，请重试')
      }
    },
    
    openTaskDetail(task) {
      this.selectedTask = task
    },
    
    closeTaskDetail() {
      this.selectedTask = null
    }
  }
}
</script>

<style scoped>
.kanban-view {
  min-height: 100vh;
  background: #f5f5f5;
}

.page-header {
  background: white;
  padding: 20px 40px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 20px;
}

.back-btn {
  padding: 8px 16px;
  background: #f0f0f0;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  transition: background-color 0.3s;
}

.back-btn:hover {
  background: #e0e0e0;
}

.header-left h1 {
  margin: 0;
  color: #333;
}

.main-content {
  padding: 20px;
  overflow-x: auto;
}

.kanban-board {
  display: flex;
  gap: 20px;
  min-width: fit-content;
  padding-bottom: 20px;
}

.member-column {
  min-width: 320px;
  background: white;
  border-radius: 10px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

.column-header {
  padding: 20px;
  border-bottom: 1px solid #eee;
  display: flex;
  align-items: center;
  gap: 15px;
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
}

.member-info {
  flex: 1;
}

.member-info h3 {
  margin: 0 0 5px 0;
  color: #333;
  font-size: 16px;
}

.member-info p {
  margin: 0;
  color: #666;
  font-size: 14px;
}

.task-count {
  background: #f0f0f0;
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 12px;
  color: #666;
}

.tasks-container {
  padding: 20px;
  max-height: 70vh;
  overflow-y: auto;
}

.status-section {
  margin-bottom: 20px;
}

.status-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 10px;
}

.status-label {
  font-weight: 600;
  font-size: 14px;
}

.status-label.pending {
  color: #ed8936;
}

.status-label.in_progress {
  color: #3182ce;
}

.status-label.completed {
  color: #38a169;
}

.task-count-badge {
  background: #f0f0f0;
  padding: 2px 6px;
  border-radius: 8px;
  font-size: 12px;
  color: #666;
}

.task-cards {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.task-card {
  background: #f9f9f9;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  padding: 15px;
  cursor: pointer;
  transition: all 0.3s;
  position: relative;
}

.task-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(0,0,0,0.1);
}

.task-card.high {
  border-left: 4px solid #e53e3e;
}

.task-card.medium {
  border-left: 4px solid #ed8936;
}

.task-card.low {
  border-left: 4px solid #38a169;
}

.task-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 8px;
}

.task-header h4 {
  margin: 0;
  color: #333;
  font-size: 14px;
  flex: 1;
  margin-right: 10px;
}

.priority-badge {
  padding: 2px 6px;
  border-radius: 8px;
  font-size: 10px;
  font-weight: 500;
}

.priority-badge.high {
  background: #fed7d7;
  color: #c53030;
}

.priority-badge.medium {
  background: #fef5e7;
  color: #d69e2e;
}

.priority-badge.low {
  background: #f0fff4;
  color: #38a169;
}

.task-description {
  color: #666;
  font-size: 12px;
  margin: 0 0 10px 0;
  line-height: 1.4;
}

.task-meta {
  display: flex;
  flex-direction: column;
  gap: 4px;
  margin-bottom: 10px;
}

.project-name {
  font-size: 11px;
  color: #888;
  font-weight: 500;
}

.due-date {
  font-size: 11px;
  color: #e53e3e;
}

.task-actions {
  display: flex;
  gap: 5px;
  justify-content: flex-end;
}

.status-btn {
  background: none;
  border: 1px solid #ddd;
  border-radius: 4px;
  padding: 4px 6px;
  cursor: pointer;
  font-size: 12px;
  transition: all 0.2s;
}

.status-btn:hover {
  background: #f0f0f0;
}

.status-btn.pending {
  border-color: #ed8936;
  color: #ed8936;
}

.status-btn.in-progress {
  border-color: #3182ce;
  color: #3182ce;
}

.status-btn.completed {
  border-color: #38a169;
  color: #38a169;
}

.status-badge {
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
}

.status-badge.pending {
  background: #fef5e7;
  color: #d69e2e;
}

.status-badge.in_progress {
  background: #ebf8ff;
  color: #3182ce;
}

.status-badge.completed {
  background: #f0fff4;
  color: #38a169;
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
  width: 90%;
  max-width: 600px;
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
  font-size: 20px;
  transition: all 0.2s ease;
}

.close-btn:hover {
  background: #f5f5f5;
  color: #333;
}

.task-detail {
  padding: 24px;
}

.detail-section {
  margin-bottom: 20px;
}

.detail-section label {
  display: block;
  margin-bottom: 6px;
  font-weight: 600;
  color: #333;
  font-size: 14px;
}

.detail-section p {
  margin: 0;
  color: #666;
  line-height: 1.5;
}
</style>