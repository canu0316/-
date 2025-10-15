<template>
  <div class="project-management">
    <header class="page-header">
      <div class="header-left">
        <button @click="$emit('navigate', 'dashboard')" class="back-btn">
          ← 返回主页
        </button>
        <h1>项目管理</h1>
      </div>
      <div class="header-right">
        <button @click="showCreateFolderModal = true" class="create-btn">
          + 新建文件夹
        </button>
        <button @click="showCreateProjectModal = true" class="create-btn" :disabled="folders.length === 0">
          + 新建项目
        </button>
      </div>
    </header>

    <main class="main-content">
      <!-- 文件夹列表 -->
      <section class="folders-section">
        <h2>文件夹</h2>
        <div class="folders-grid" v-if="folders.length > 0">
          <div 
            v-for="folder in folders" 
            :key="folder.id" 
            class="folder-card"
            @click="selectFolder(folder)"
            :class="{ active: selectedFolder && selectedFolder.id === folder.id }"
          >
            <div class="folder-icon">📁</div>
            <div class="folder-info">
              <h3>{{ folder.name }}</h3>
              <p>{{ folder.description || '暂无描述' }}</p>
              <div class="folder-meta">
                <span>{{ folder.project_count }} 个项目</span>
                <span>创建者: {{ folder.creator_name }}</span>
              </div>
            </div>
            <div class="folder-actions">
              <button @click.stop="editFolder(folder)" class="action-btn">编辑</button>
              <button @click.stop="deleteFolder(folder)" class="action-btn danger">删除</button>
            </div>
          </div>
        </div>
        <div v-else class="empty-state">
          <p>暂无文件夹，请先创建一个文件夹</p>
        </div>
      </section>

      <!-- 项目列表 -->
      <section class="projects-section" v-if="selectedFolder">
        <h2>{{ selectedFolder.name }} - 项目列表</h2>
        <div class="projects-grid" v-if="projects.length > 0">
          <div 
            v-for="project in projects" 
            :key="project.id" 
            class="project-card"
            @click="viewProject(project)"
          >
            <div class="project-header">
              <h3>{{ project.name }}</h3>
              <span class="status-badge" :class="project.status">{{ getStatusText(project.status) }}</span>
            </div>
            <p class="project-description">{{ project.description || '暂无描述' }}</p>
            <div class="project-meta">
              <div class="meta-item">
                <span class="label">优先级:</span>
                <span class="priority-badge" :class="project.priority">{{ getPriorityText(project.priority) }}</span>
              </div>
              <div class="meta-item">
                <span class="label">任务数:</span>
                <span>{{ project.task_count }}</span>
              </div>
              <div class="meta-item">
                <span class="label">负责人:</span>
                <span>{{ project.managers && project.managers.length > 0 ? project.managers.map(m => m.name).join(', ') : '暂无' }}</span>
              </div>
            </div>
            <div class="project-dates" v-if="project.start_date || project.end_date">
              <span v-if="project.start_date">开始: {{ formatDate(project.start_date) }}</span>
              <span v-if="project.end_date">结束: {{ formatDate(project.end_date) }}</span>
            </div>
            <div class="project-actions">
              <button @click.stop="editProject(project)" class="action-btn">编辑</button>
              <button @click.stop="deleteProject(project)" class="action-btn danger">删除</button>
            </div>
          </div>
        </div>
        <div v-else class="empty-state">
          <p>该文件夹下暂无项目</p>
        </div>
      </section>
    </main>

    <!-- 创建文件夹模态框 -->
    <div v-if="showCreateFolderModal" class="modal-overlay" @click="showCreateFolderModal = false">
      <div class="modal" @click.stop>
        <h3>创建文件夹</h3>
        <form @submit.prevent="createFolder">
          <div class="form-group">
            <label>文件夹名称 *</label>
            <input v-model="folderForm.name" type="text" required>
          </div>
          <div class="form-group">
            <label>描述</label>
            <textarea v-model="folderForm.description" rows="3"></textarea>
          </div>
          <div class="form-actions">
            <button type="button" @click="showCreateFolderModal = false" class="cancel-btn">取消</button>
            <button type="submit" class="submit-btn">创建</button>
          </div>
        </form>
      </div>
    </div>

    <!-- 创建项目模态框 -->
    <div v-if="showCreateProjectModal" class="modal-overlay" @click="showCreateProjectModal = false">
      <div class="modal" @click.stop>
        <h3>创建项目</h3>
        <form @submit.prevent="createProject">
          <div class="form-group">
            <label>所属文件夹 *</label>
            <select v-model="projectForm.folder_id" required>
              <option value="">请选择文件夹</option>
              <option v-for="folder in folders" :key="folder.id" :value="folder.id">
                {{ folder.name }}
              </option>
            </select>
          </div>
          <div class="form-group">
            <label>项目名称 *</label>
            <input v-model="projectForm.name" type="text" required>
          </div>
          <div class="form-group">
            <label>描述</label>
            <textarea v-model="projectForm.description" rows="3"></textarea>
          </div>
          <div class="form-group">
            <label>负责人 *</label>
            <div class="managers-selection">
              <div 
                v-for="user in users" 
                :key="user.id" 
                class="manager-option"
              >
                <input 
                  type="checkbox" 
                  :id="'manager-' + user.id" 
                  :value="user.id" 
                  v-model="projectForm.manager_ids"
                >
                <label :for="'manager-' + user.id">{{ user.name }} ({{ user.username }})</label>
              </div>
            </div>
            <div v-if="projectForm.manager_ids.length === 0" class="validation-error">
              请至少选择一个负责人
            </div>
          </div>
          <div class="form-row">
            <div class="form-group">
              <label>状态</label>
              <select v-model="projectForm.status">
                <option value="pending">未开始</option>
                <option value="in_progress">进行中</option>
                <option value="completed">已完成</option>
              </select>
            </div>
            <div class="form-group">
              <label>优先级</label>
              <select v-model="projectForm.priority">
                <option value="low">低</option>
                <option value="medium">中</option>
                <option value="high">高</option>
              </select>
            </div>
          </div>
          <div class="form-row">
            <div class="form-group">
              <label>开始日期</label>
              <input v-model="projectForm.start_date" type="date">
            </div>
            <div class="form-group">
              <label>结束日期</label>
              <input v-model="projectForm.end_date" type="date">
            </div>
          </div>
          <div class="form-actions">
            <button type="button" @click="showCreateProjectModal = false" class="cancel-btn">取消</button>
            <button type="submit" class="submit-btn">创建</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'ProjectManagement',
  props: {
    user: {
      type: Object,
      required: true
    }
  },
  data() {
    return {
      folders: [],
      projects: [],
      users: [],
      selectedFolder: null,
      showCreateFolderModal: false,
      showCreateProjectModal: false,
      folderForm: {
        name: '',
        description: ''
      },
      projectForm: {
        folder_id: '',
        name: '',
        description: '',
        status: 'pending',
        priority: 'medium',
        start_date: '',
        end_date: '',
        manager_ids: []
      }
    }
  },
  async mounted() {
    await this.loadFolders()
    await this.loadUsers()
  },
  methods: {
    async loadFolders() {
      try {
        const response = await axios.get('/api/folders')
        this.folders = response.data
        // 自动选择第一个文件夹并加载其项目
        if (this.folders.length > 0) {
          await this.selectFolder(this.folders[0])
        }
      } catch (error) {
        console.error('加载文件夹失败:', error)
        alert('加载文件夹失败')
      }
    },
    
    async loadUsers() {
      try {
        const response = await axios.get('/api/users')
        this.users = response.data
      } catch (error) {
        console.error('加载用户列表失败:', error)
        alert('加载用户列表失败')
      }
    },
    
    async loadProjects(folderId) {
      try {
        const response = await axios.get(`/api/projects?folder_id=${folderId}`)
        this.projects = response.data
      } catch (error) {
        console.error('加载项目失败:', error)
        alert('加载项目失败')
      }
    },
    
    async selectFolder(folder) {
      this.selectedFolder = folder
      await this.loadProjects(folder.id)
    },
    
    async createFolder() {
      try {
        const response = await axios.post('/api/folders', this.folderForm)
        this.folders.push(response.data)
        this.showCreateFolderModal = false
        this.folderForm = { name: '', description: '' }
        alert('文件夹创建成功')
      } catch (error) {
        console.error('创建文件夹失败:', error)
        alert('创建文件夹失败')
      }
    },
    
    async createProject() {
      // 验证负责人
      if (this.projectForm.manager_ids.length === 0) {
        alert('请至少选择一个负责人')
        return
      }
      
      try {
        const response = await axios.post('/api/projects', this.projectForm)
        if (this.selectedFolder && this.selectedFolder.id == this.projectForm.folder_id) {
          this.projects.push(response.data)
        }
        this.showCreateProjectModal = false
        this.projectForm = {
          folder_id: '',
          name: '',
          description: '',
          status: 'pending',
          priority: 'medium',
          start_date: '',
          end_date: '',
          manager_ids: []
        }
        alert('项目创建成功')
        await this.loadFolders() // 重新加载文件夹以更新项目计数
      } catch (error) {
        console.error('创建项目失败:', error)
        alert('创建项目失败')
      }
    },
    
    editFolder(folder) {
      // TODO: 实现编辑文件夹功能
      console.log('编辑文件夹:', folder)
    },
    
    async deleteFolder(folder) {
      if (!confirm(`确定要删除文件夹 "${folder.name}" 吗？这将同时删除其下的所有项目。`)) {
        return
      }
      
      try {
        await axios.delete(`/api/folders/${folder.id}`)
        this.folders = this.folders.filter(f => f.id !== folder.id)
        if (this.selectedFolder && this.selectedFolder.id === folder.id) {
          this.selectedFolder = null
          this.projects = []
        }
        alert('文件夹删除成功')
      } catch (error) {
        console.error('删除文件夹失败:', error)
        alert('删除文件夹失败')
      }
    },
    
    editProject(project) {
      // TODO: 实现编辑项目功能
      console.log('编辑项目:', project)
    },
    
    async deleteProject(project) {
      if (!confirm(`确定要删除项目 "${project.name}" 吗？`)) {
        return
      }
      
      try {
        await axios.delete(`/api/projects/${project.id}`)
        this.projects = this.projects.filter(p => p.id !== project.id)
        alert('项目删除成功')
        await this.loadFolders() // 重新加载文件夹以更新项目计数
      } catch (error) {
        console.error('删除项目失败:', error)
        alert('删除项目失败')
      }
    },
    
    viewProject(project) {
      // TODO: 跳转到项目详情页面
      this.$emit('navigate', 'project-details', { projectId: project.id })
    },
    
    getStatusText(status) {
      const statusMap = {
        'pending': '未开始',
        'in_progress': '进行中',
        'completed': '已完成'
      }
      return statusMap[status] || status
    },
    
    getPriorityText(priority) {
      const priorityMap = {
        'low': '低',
        'medium': '中',
        'high': '高'
      }
      return priorityMap[priority] || priority
    },
    
    formatDate(dateString) {
      return new Date(dateString).toLocaleDateString('zh-CN')
    }
  }
}
</script>

<style scoped>
.project-management {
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

.header-right {
  display: flex;
  gap: 10px;
}

.create-btn {
  padding: 10px 20px;
  background: #667eea;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  transition: background-color 0.3s;
}

.create-btn:hover:not(:disabled) {
  background: #5a6fd8;
}

.create-btn:disabled {
  background: #ccc;
  cursor: not-allowed;
}

.main-content {
  padding: 40px;
  max-width: 1400px;
  margin: 0 auto;
}

.folders-section, .projects-section {
  margin-bottom: 40px;
}

.folders-section h2, .projects-section h2 {
  color: #333;
  margin-bottom: 20px;
  font-size: 24px;
}

.folders-grid, .projects-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 20px;
}

.folder-card, .project-card {
  background: white;
  border-radius: 10px;
  padding: 20px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
  cursor: pointer;
  transition: all 0.3s;
}

.folder-card:hover, .project-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 20px rgba(0,0,0,0.15);
}

.folder-card.active {
  border: 2px solid #667eea;
}

.folder-card {
  display: flex;
  align-items: flex-start;
  gap: 15px;
}

.folder-icon {
  font-size: 32px;
  margin-top: 5px;
}

.folder-info {
  flex: 1;
}

.folder-info h3 {
  margin: 0 0 8px 0;
  color: #333;
  font-size: 18px;
}

.folder-info p {
  margin: 0 0 10px 0;
  color: #666;
  font-size: 14px;
}

.folder-meta {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 12px;
  color: #888;
}

.project-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 10px;
}

.project-header h3 {
  margin: 0;
  color: #333;
  font-size: 18px;
  flex: 1;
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

.project-description {
  color: #666;
  font-size: 14px;
  margin: 0 0 15px 0;
  line-height: 1.4;
}

.project-meta {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 15px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
}

.meta-item .label {
  color: #888;
  min-width: 60px;
}

.priority-badge {
  padding: 2px 6px;
  border-radius: 8px;
  font-size: 12px;
  font-weight: 500;
}

.priority-badge.low {
  background: #f7fafc;
  color: #718096;
}

.priority-badge.medium {
  background: #fef5e7;
  color: #d69e2e;
}

.priority-badge.high {
  background: #fed7d7;
  color: #e53e3e;
}

.project-dates {
  display: flex;
  gap: 15px;
  font-size: 12px;
  color: #888;
  margin-bottom: 15px;
}

.folder-actions, .project-actions {
  display: flex;
  gap: 8px;
}

.action-btn {
  padding: 6px 12px;
  border: 1px solid #ddd;
  background: white;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
  transition: all 0.3s;
}

.action-btn:hover {
  background: #f5f5f5;
}

.action-btn.danger {
  color: #e53e3e;
  border-color: #e53e3e;
}

.action-btn.danger:hover {
  background: #e53e3e;
  color: white;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #888;
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal {
  background: white;
  border-radius: 10px;
  padding: 30px;
  width: 90%;
  max-width: 500px;
  max-height: 80vh;
  overflow-y: auto;
}

.modal h3 {
  margin: 0 0 20px 0;
  color: #333;
}

.form-group {
  margin-bottom: 20px;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 15px;
}

.form-group label {
  display: block;
  margin-bottom: 5px;
  color: #333;
  font-weight: 500;
}

.form-group input,
.form-group select,
.form-group textarea {
  width: 100%;
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
}

.form-group textarea {
  resize: vertical;
}

.form-actions {
  display: flex;
  gap: 10px;
  justify-content: flex-end;
  margin-top: 30px;
}

.cancel-btn {
  padding: 10px 20px;
  background: #f5f5f5;
  border: 1px solid #ddd;
  border-radius: 4px;
  cursor: pointer;
}

.submit-btn {
  padding: 10px 20px;
  background: #667eea;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.submit-btn:hover {
  background: #5a6fd8;
}

/* 负责人选择样式 */
.managers-selection {
  max-height: 150px;
  overflow-y: auto;
  border: 1px solid #ddd;
  border-radius: 4px;
  padding: 10px;
  background: #f9f9f9;
}

.manager-option {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
  padding: 4px 0;
}

.manager-option:last-child {
  margin-bottom: 0;
}

.manager-option input[type="checkbox"] {
  margin-right: 8px;
  width: auto;
}

.manager-option label {
  margin: 0;
  cursor: pointer;
  font-weight: normal;
  color: #555;
}

.manager-option label:hover {
  color: #333;
}

.validation-error {
  color: #e74c3c;
  font-size: 12px;
  margin-top: 5px;
}
</style>