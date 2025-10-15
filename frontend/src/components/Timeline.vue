<template>
  <div class="timeline">
    <div class="timeline-header">
      <div class="header-left">
        <button @click="$emit('navigate', 'dashboard')" class="back-btn">
          ← 返回主页
        </button>
        <h2>时间轴</h2>
      </div>
      <div class="timeline-controls">
        <!-- 视图切换 -->
        <div class="view-toggle">
          <button 
            :class="['toggle-btn', { active: currentView === 'projects' }]"
            @click="currentView = 'projects'"
          >
            项目时间轴
          </button>
          <button 
            :class="['toggle-btn', { active: currentView === 'tasks' }]"
            @click="currentView = 'tasks'"
          >
            任务时间轴
          </button>
        </div>
        
        <!-- 日期筛选 -->
        <div class="date-filter">
          <input 
            v-model="startDate" 
            type="date" 
            placeholder="开始日期"
            @change="loadTimelineData"
          >
          <span>至</span>
          <input 
            v-model="endDate" 
            type="date" 
            placeholder="结束日期"
            @change="loadTimelineData"
          >
          <button @click="clearDateFilter" class="clear-btn">清除</button>
        </div>
      </div>
    </div>

    <!-- 统计信息 -->
    <div class="timeline-stats">
      <div class="stat-card">
        <div class="stat-number">{{ totalCount }}</div>
        <div class="stat-label">总{{ currentView === 'projects' ? '项目' : '任务' }}数</div>
      </div>
      <div class="stat-card" v-if="dateRange.start">
        <div class="stat-period">{{ formatDateRange() }}</div>
        <div class="stat-label">筛选时间段</div>
      </div>
    </div>

    <!-- 时间轴图表 -->
    <div class="timeline-content" v-if="!loading">
      <div v-if="timelineData.length === 0" class="empty-state">
        <div class="empty-icon">📅</div>
        <div class="empty-text">暂无{{ currentView === 'projects' ? '项目' : '任务' }}数据</div>
      </div>
      
      <div v-else class="chart-container">
        <canvas ref="timelineChart" class="timeline-chart"></canvas>
      </div>
      
      <!-- 详细数据表格 -->
      <div v-if="timelineData.length > 0" class="data-table">
        <h3>详细数据</h3>
        <table class="timeline-table">
          <thead>
            <tr>
              <th>时间</th>
              <th>数量</th>
              <th>详情</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="period in timelineData" :key="period.month">
              <td>{{ formatMonth(period.month) }}</td>
              <td>{{ period.count }}</td>
              <td>
                <button 
                  class="detail-btn" 
                  @click="togglePeriodDetails(period.month)"
                >
                  {{ expandedPeriods.includes(period.month) ? '收起' : '展开' }}
                </button>
              </td>
            </tr>
          </tbody>
        </table>
        
        <!-- 展开的详细信息 -->
        <div 
          v-for="period in timelineData" 
          :key="'details-' + period.month"
          v-show="expandedPeriods.includes(period.month)"
          class="period-details"
        >
          <h4>{{ formatMonth(period.month) }} - {{ period.count }} 个{{ currentView === 'projects' ? '项目' : '任务' }}</h4>
          
          <!-- 项目详情 -->
          <div v-if="currentView === 'projects'" class="items-list">
            <div 
              v-for="project in period.projects" 
              :key="project.id"
              class="item-card"
            >
              <div class="item-header">
                <span class="item-title">{{ project.name }}</span>
                <div class="item-badges">
                  <span class="status-badge" :class="project.status">{{ getStatusText(project.status) }}</span>
                  <span class="priority-badge" :class="project.priority">{{ getPriorityText(project.priority) }}</span>
                </div>
              </div>
              <div class="item-info">
                <span>负责人: {{ project.managers && project.managers.length > 0 ? project.managers.join(', ') : '暂无' }}</span>
                <span>文件夹: {{ project.folder_name }}</span>
                <span>创建时间: {{ formatDateTime(project.created_at) }}</span>
              </div>
            </div>
          </div>
          
          <!-- 任务详情 -->
          <div v-if="currentView === 'tasks'" class="items-list">
            <div 
              v-for="task in period.tasks" 
              :key="task.id"
              class="item-card"
            >
              <div class="item-header">
                <span class="item-title">{{ task.title }}</span>
                <div class="item-badges">
                  <span class="status-badge" :class="task.status">{{ getStatusText(task.status) }}</span>
                  <span class="priority-badge" :class="task.priority">{{ getPriorityText(task.priority) }}</span>
                </div>
              </div>
              <div class="item-info">
                <span>创建者: {{ task.creator_name }}</span>
                <span v-if="task.assignee_name">负责人: {{ task.assignee_name }}</span>
                <span>项目: {{ task.project_name }}</span>
                <span>创建时间: {{ formatDateTime(task.created_at) }}</span>
                <span v-if="task.completed_at">完成时间: {{ formatDateTime(task.completed_at) }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 加载状态 -->
    <div v-if="loading" class="loading-state">
      <div class="loading-spinner"></div>
      <div class="loading-text">加载中...</div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
import Chart from 'chart.js/auto'

export default {
  name: 'Timeline',
  props: {
    user: {
      type: Object,
      required: true
    }
  },
  data() {
    return {
      currentView: 'projects', // 'projects' or 'tasks'
      timelineData: [],
      totalCount: 0,
      dateRange: {
        start: null,
        end: null
      },
      startDate: '',
      endDate: '',
      loading: false,
      chart: null,
      expandedPeriods: []
    }
  },
  mounted() {
    this.loadTimelineData()
  },
  watch: {
    currentView() {
      this.loadTimelineData()
    },
    timelineData() {
      this.$nextTick(() => {
        this.createChart()
      })
    }
  },
  methods: {
    async loadTimelineData() {
      this.loading = true
      try {
        const endpoint = this.currentView === 'projects' ? '/api/timeline/projects' : '/api/timeline/tasks'
        const params = {}
        
        if (this.startDate) {
          params.start_date = this.startDate
        }
        if (this.endDate) {
          params.end_date = this.endDate
        }
        
        const response = await axios.get(endpoint, { params })
        this.timelineData = response.data.timeline
        this.totalCount = response.data.total_count
        this.dateRange = response.data.date_range
      } catch (error) {
        console.error('加载时间轴数据失败:', error)
        alert('加载时间轴数据失败: ' + (error.response?.data?.error || error.message))
      } finally {
        this.loading = false
      }
    },
    
    createChart() {
      if (this.chart) {
        this.chart.destroy()
      }
      
      const ctx = this.$refs.timelineChart
      if (!ctx || this.timelineData.length === 0) return
      
      const labels = this.timelineData.map(period => this.formatMonth(period.month))
      const data = this.timelineData.map(period => period.count)
      
      this.chart = new Chart(ctx, {
        type: 'line',
        data: {
          labels: labels,
          datasets: [{
            label: `${this.currentView === 'projects' ? '项目' : '任务'}数量`,
            data: data,
            borderColor: '#667eea',
            backgroundColor: 'rgba(102, 126, 234, 0.1)',
            borderWidth: 3,
            fill: true,
            tension: 0.4,
            pointBackgroundColor: '#667eea',
            pointBorderColor: '#ffffff',
            pointBorderWidth: 2,
            pointRadius: 6,
            pointHoverRadius: 8
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            title: {
              display: true,
              text: `${this.currentView === 'projects' ? '项目' : '任务'}时间轴统计`,
              font: {
                size: 18,
                weight: 'bold'
              },
              color: '#333'
            },
            legend: {
              display: true,
              position: 'top'
            }
          },
          scales: {
            x: {
              title: {
                display: true,
                text: '时间',
                font: {
                  size: 14,
                  weight: 'bold'
                }
              },
              grid: {
                display: true,
                color: 'rgba(0, 0, 0, 0.1)'
              }
            },
            y: {
              title: {
                display: true,
                text: '数量',
                font: {
                  size: 14,
                  weight: 'bold'
                }
              },
              beginAtZero: true,
              grid: {
                display: true,
                color: 'rgba(0, 0, 0, 0.1)'
              },
              ticks: {
                stepSize: 1
              }
            }
          },
          interaction: {
            intersect: false,
            mode: 'index'
          },
          hover: {
            animationDuration: 300
          },
          animation: {
            duration: 1000,
            easing: 'easeInOutQuart'
          }
        }
      })
    },
    
    togglePeriodDetails(month) {
      const index = this.expandedPeriods.indexOf(month)
      if (index > -1) {
        this.expandedPeriods.splice(index, 1)
      } else {
        this.expandedPeriods.push(month)
      }
    },
    
    clearDateFilter() {
      this.startDate = ''
      this.endDate = ''
      this.loadTimelineData()
    },
    
    formatMonth(monthStr) {
      const [year, month] = monthStr.split('-')
      return `${year}年${parseInt(month)}月`
    },
    
    formatDateTime(dateTimeStr) {
      const date = new Date(dateTimeStr)
      return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
      })
    },
    
    formatDateRange() {
      if (!this.dateRange.start && !this.dateRange.end) return '全部时间'
      const start = this.dateRange.start || '开始'
      const end = this.dateRange.end || '现在'
      return `${start} 至 ${end}`
    },
    
    getStatusText(status) {
      const statusMap = {
        'pending': '待开始',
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
    }
  },
  
  beforeUnmount() {
    if (this.chart) {
      this.chart.destroy()
    }
  }
}
</script>

<style scoped>
.timeline {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 20px;
}

.timeline-header {
  background: white;
  padding: 20px;
  border-radius: 12px;
  margin-bottom: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.header-left {
  display: flex;
  align-items: center;
  gap: 20px;
}

.back-btn {
  background: #f8f9fa;
  border: 1px solid #dee2e6;
  border-radius: 8px;
  padding: 8px 16px;
  color: #495057;
  text-decoration: none;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.back-btn:hover {
  background: #e9ecef;
  border-color: #adb5bd;
  color: #212529;
}

.timeline-header h2 {
  margin: 0 0 20px 0;
  color: #333;
  font-size: 24px;
  font-weight: 600;
}

.timeline-controls {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
  flex-wrap: wrap;
}

.view-toggle {
  display: flex;
  background: #f0f0f0;
  border-radius: 8px;
  padding: 4px;
}

.toggle-btn {
  padding: 10px 20px;
  border: none;
  background: transparent;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  color: #666;
  transition: all 0.2s ease;
}

.toggle-btn.active {
  background: white;
  color: #667eea;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.date-filter {
  display: flex;
  align-items: center;
  gap: 10px;
}

.date-filter input {
  padding: 8px 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 14px;
}

.date-filter span {
  color: #666;
  font-size: 14px;
}

.clear-btn {
  padding: 8px 16px;
  background: #f5f5f5;
  border: 1px solid #ddd;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  color: #666;
  transition: all 0.2s ease;
}

.clear-btn:hover {
  background: #e9e9e9;
}

.timeline-stats {
  display: flex;
  gap: 20px;
  margin-bottom: 20px;
}

.stat-card {
  background: white;
  padding: 20px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  text-align: center;
  min-width: 150px;
}

.stat-number {
  font-size: 32px;
  font-weight: 700;
  color: #667eea;
  margin-bottom: 5px;
}

.stat-period {
  font-size: 16px;
  font-weight: 600;
  color: #333;
  margin-bottom: 5px;
}

.stat-label {
  font-size: 14px;
  color: #666;
}

.timeline-content {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  overflow: hidden;
}

.chart-container {
  padding: 20px;
  height: 400px;
  position: relative;
}

.timeline-chart {
  width: 100% !important;
  height: 100% !important;
}

.data-table {
  padding: 20px;
  border-top: 1px solid #eee;
}

.data-table h3 {
  margin: 0 0 20px 0;
  color: #333;
  font-size: 18px;
  font-weight: 600;
}

.timeline-table {
  width: 100%;
  border-collapse: collapse;
  margin-bottom: 20px;
}

.timeline-table th,
.timeline-table td {
  padding: 12px;
  text-align: left;
  border-bottom: 1px solid #eee;
}

.timeline-table th {
  background: #f8f9fa;
  font-weight: 600;
  color: #333;
}

.detail-btn {
  padding: 6px 12px;
  background: #667eea;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
  transition: background-color 0.2s ease;
}

.detail-btn:hover {
  background: #5a6fd8;
}

.period-details {
  margin-top: 20px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  border: 1px solid #eee;
}

.period-details h4 {
  margin: 0 0 16px 0;
  color: #333;
  font-size: 16px;
  font-weight: 600;
}

.items-list {
  display: grid;
  gap: 12px;
}

.item-card {
  background: white;
  padding: 16px;
  border-radius: 8px;
  border: 1px solid #e9ecef;
  transition: box-shadow 0.2s ease;
}

.item-card:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.item-card .item-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.item-card .item-title {
  font-weight: 600;
  color: #333;
  flex: 1;
  margin-right: 12px;
}

.item-badges {
  display: flex;
  gap: 6px;
}

.item-info {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  font-size: 14px;
  color: #666;
}

.item-info span {
  white-space: nowrap;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.empty-text {
  font-size: 16px;
  color: #666;
}

.timeline-list {
  padding: 0;
}

.timeline-period {
  border-bottom: 1px solid #eee;
}

.timeline-period:last-child {
  border-bottom: none;
}

.period-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  background: #f8f9fa;
  border-bottom: 1px solid #eee;
}

.period-date {
  font-size: 18px;
  font-weight: 600;
  color: #333;
}

.period-count {
  font-size: 14px;
  color: #666;
  background: #e9ecef;
  padding: 4px 12px;
  border-radius: 12px;
}

.period-items {
  padding: 0;
}

.timeline-item {
  padding: 20px;
  border-bottom: 1px solid #f0f0f0;
  transition: background-color 0.2s ease;
}

.timeline-item:hover {
  background: #f8f9fa;
}

.timeline-item:last-child {
  border-bottom: none;
}

.item-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.item-title {
  font-size: 16px;
  font-weight: 600;
  color: #333;
  flex: 1;
  margin-right: 16px;
}

.item-meta {
  display: flex;
  gap: 8px;
}

.status-badge, .priority-badge {
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
}

.status-badge.pending {
  background: #fff3cd;
  color: #856404;
}

.status-badge.in_progress {
  background: #cce5ff;
  color: #0066cc;
}

.status-badge.completed {
  background: #d4edda;
  color: #155724;
}

.priority-badge.low {
  background: #e2e3e5;
  color: #6c757d;
}

.priority-badge.medium {
  background: #fff3cd;
  color: #856404;
}

.priority-badge.high {
  background: #f8d7da;
  color: #721c24;
}

.item-details {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 12px;
}

.detail-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.detail-label {
  font-size: 14px;
  color: #666;
  font-weight: 500;
  min-width: 60px;
}

.detail-value {
  font-size: 14px;
  color: #333;
}

.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #667eea;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 16px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.loading-text {
  font-size: 16px;
  color: #666;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .timeline {
    padding: 10px;
  }
  
  .timeline-controls {
    flex-direction: column;
    align-items: stretch;
  }
  
  .date-filter {
    flex-wrap: wrap;
    justify-content: center;
  }
  
  .timeline-stats {
    flex-direction: column;
  }
  
  .period-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }
  
  .item-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }
  
  .item-details {
    grid-template-columns: 1fr;
  }
}
</style>