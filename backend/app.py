from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os

app = Flask(__name__)

# 配置
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///project.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'jwt-secret-string'
# JWT token过期时间设置为8小时
from datetime import timedelta
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=8)

# 初始化扩展
db = SQLAlchemy(app)
CORS(app)
jwt = JWTManager(app)

# JWT错误处理器
@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    print(f"Token过期: {jwt_header}, {jwt_payload}")
    return jsonify({'error': 'Token已过期'}), 401

@jwt.invalid_token_loader
def invalid_token_callback(error):
    print(f"Token无效: {error}")
    return jsonify({'error': 'Token无效'}), 401

@jwt.unauthorized_loader
def missing_token_callback(error):
    print(f"缺少Token: {error}")
    return jsonify({'error': '缺少Authorization header'}), 401

@jwt.additional_claims_loader
def add_claims_to_access_token(identity):
    return {}

@jwt.user_identity_loader
def user_identity_lookup(user):
    return user

# 用户模型
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='member')  # 'leader' or 'member'
    name = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'role': self.role,
            'name': self.name,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

# 文件夹模型
class Folder(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    creator = db.relationship('User', backref='created_folders')
    projects = db.relationship('Project', backref='folder', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'created_by': self.created_by,
            'creator_name': self.creator.name,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'project_count': len(self.projects)
        }

# 项目负责人关联表
project_managers = db.Table('project_managers',
    db.Column('project_id', db.Integer, db.ForeignKey('project.id'), primary_key=True),
    db.Column('user_id', db.Integer, db.ForeignKey('user.id'), primary_key=True)
)

# 项目模型
class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    folder_id = db.Column(db.Integer, db.ForeignKey('folder.id'), nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    status = db.Column(db.String(20), nullable=False, default='pending')  # 'pending', 'in_progress', 'completed'
    priority = db.Column(db.String(20), nullable=False, default='medium')  # 'low', 'medium', 'high'
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    creator = db.relationship('User', backref='created_projects')
    managers = db.relationship('User', secondary=project_managers, backref='managed_projects')
    tasks = db.relationship('Task', backref='project', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'folder_id': self.folder_id,
            'folder_name': self.folder.name,
            'managers': [{'id': manager.id, 'name': manager.name} for manager in self.managers],
            'status': self.status,
            'priority': self.priority,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'task_count': len(self.tasks)
        }

# 任务模型
class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False)
    assigned_to = db.Column(db.Integer, db.ForeignKey('user.id'))
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    status = db.Column(db.String(20), nullable=False, default='pending')  # 'pending', 'in_progress', 'completed'
    priority = db.Column(db.String(20), nullable=False, default='medium')  # 'low', 'medium', 'high'
    due_date = db.Column(db.Date)
    completed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    assignee = db.relationship('User', foreign_keys=[assigned_to], backref='assigned_tasks')
    creator = db.relationship('User', foreign_keys=[created_by], backref='created_tasks')
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'project_id': self.project_id,
            'project_name': self.project.name,
            'assigned_to': self.assigned_to,
            'assignee_name': self.assignee.name if self.assignee else None,
            'created_by': self.created_by,
            'creator_name': self.creator.name,
            'status': self.status,
            'priority': self.priority,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

# 测试接口
@app.route('/api/hello', methods=['GET'])
def hello():
    return jsonify({
        'message': 'Hello from 中东后端运营项目管理平台 Backend!',
        'status': 'success',
        'version': '1.0.0'
    })

# 健康检查接口
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'database': 'connected'
    })

# JWT测试接口
@app.route('/api/test-jwt', methods=['GET'])
@jwt_required()
def test_jwt():
    current_user_id = int(get_jwt_identity())
    return jsonify({
        'message': 'JWT验证成功',
        'user_id': current_user_id
    }), 200

# 用户注册接口
@app.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        name = data.get('name')
        role = data.get('role', 'member')
        
        if not username or not password or not name:
            return jsonify({'error': '用户名、密码和姓名不能为空'}), 400
        
        # 检查用户名是否已存在
        if User.query.filter_by(username=username).first():
            return jsonify({'error': '用户名已存在'}), 400
        
        # 创建新用户
        user = User(username=username, name=name, role=role)
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify({
            'message': '注册成功',
            'user': user.to_dict()
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 用户登录接口
@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'error': '用户名和密码不能为空'}), 400
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            access_token = create_access_token(identity=str(user.id))
            return jsonify({
                'message': '登录成功',
                'access_token': access_token,
                'user': user.to_dict()
            }), 200
        else:
            return jsonify({'error': '用户名或密码错误'}), 401
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 获取当前用户信息接口
@app.route('/api/user/profile', methods=['GET'])
@jwt_required()
def get_user_profile():
    try:
        current_user_id = int(get_jwt_identity())
        user = User.query.get(current_user_id)
        
        if not user:
            return jsonify({'error': '用户不存在'}), 404
        
        return jsonify({
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 创建用户接口（添加团队成员）
@app.route('/api/users', methods=['POST'])
@jwt_required()
def create_user():
    try:
        current_user_id = int(get_jwt_identity())
        current_user = User.query.get(current_user_id)
        
        # 只有团队领导可以创建用户
        if current_user.role != 'leader':
            return jsonify({'error': '只有团队领导可以添加成员'}), 403
        
        data = request.get_json()
        
        if not data or not data.get('username') or not data.get('password'):
            return jsonify({'error': '用户名和密码不能为空'}), 400
        
        # 检查用户名是否已存在
        existing_user = User.query.filter_by(username=data['username']).first()
        if existing_user:
            return jsonify({'error': '用户名已存在'}), 400
        
        # 创建新用户，使用用户名作为显示名称
        new_user = User(
            username=data['username'],
            name=data['username'],  # 使用用户名作为显示名称
            role=data.get('role', 'member')  # 默认为成员
        )
        new_user.set_password(data['password'])
        
        db.session.add(new_user)
        db.session.commit()
        
        return jsonify({
            'message': '用户创建成功',
            'user': new_user.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# 获取所有用户列表
@app.route('/api/users', methods=['GET'])
@jwt_required()
def get_users():
    users = User.query.all()
    return jsonify([user.to_dict() for user in users]), 200

# 删除用户接口
@app.route('/api/users/<int:user_id>', methods=['DELETE'])
@jwt_required()
def delete_user(user_id):
    try:
        current_user_id = int(get_jwt_identity())
        current_user = User.query.get(current_user_id)
        
        # 只有团队领导可以删除用户
        if current_user.role != 'leader':
            return jsonify({'error': '只有团队领导可以删除用户'}), 403
        
        user_to_delete = User.query.get(user_id)
        if not user_to_delete:
            return jsonify({'error': '用户不存在'}), 404
        
        # 删除用户前，需要处理相关数据
        # 将该用户创建的文件夹转移给当前用户（团队领导）
        folders = Folder.query.filter_by(created_by=user_id).all()
        for folder in folders:
            folder.created_by = current_user_id
        
        # 将该用户创建的项目转移给当前用户（团队领导）
        projects = Project.query.filter_by(created_by=user_id).all()
        for project in projects:
            project.created_by = current_user_id
        
        # 将该用户创建的任务转移给当前用户（团队领导）
        created_tasks = Task.query.filter_by(created_by=user_id).all()
        for task in created_tasks:
            task.created_by = current_user_id
        
        # 将分配给该用户的任务设为未分配
        assigned_tasks = Task.query.filter_by(assigned_to=user_id).all()
        for task in assigned_tasks:
            task.assigned_to = None
        
        # 删除用户
        db.session.delete(user_to_delete)
        db.session.commit()
        
        return jsonify({'message': '用户删除成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# ========== 文件夹管理API ==========

# 获取所有文件夹
@app.route('/api/folders', methods=['GET'])
@jwt_required()
def get_folders():
    folders = Folder.query.all()
    return jsonify([folder.to_dict() for folder in folders]), 200

# 创建文件夹
@app.route('/api/folders', methods=['POST'])
@jwt_required()
def create_folder():
    current_user_id = int(get_jwt_identity())
    data = request.get_json()
    
    if not data or not data.get('name'):
        return jsonify({'error': '文件夹名称不能为空'}), 400
    
    folder = Folder(
        name=data['name'],
        description=data.get('description', ''),
        created_by=current_user_id
    )
    
    try:
        db.session.add(folder)
        db.session.commit()
        return jsonify(folder.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '创建文件夹失败'}), 500

# 更新文件夹
@app.route('/api/folders/<int:folder_id>', methods=['PUT'])
@jwt_required()
def update_folder(folder_id):
    current_user_id = int(get_jwt_identity())
    folder = Folder.query.get(folder_id)
    
    if not folder:
        return jsonify({'error': '文件夹不存在'}), 404
    
    # 检查权限（只有创建者可以修改）
    if folder.created_by != current_user_id:
        return jsonify({'error': '没有权限修改此文件夹'}), 403
    
    data = request.get_json()
    if not data:
        return jsonify({'error': '请求数据不能为空'}), 400
    
    if 'name' in data:
        folder.name = data['name']
    if 'description' in data:
        folder.description = data['description']
    
    try:
        db.session.commit()
        return jsonify(folder.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '更新文件夹失败'}), 500

# 删除文件夹
@app.route('/api/folders/<int:folder_id>', methods=['DELETE'])
@jwt_required()
def delete_folder(folder_id):
    current_user_id = int(get_jwt_identity())
    current_user = User.query.get(current_user_id)
    folder = Folder.query.get(folder_id)
    
    if not folder:
        return jsonify({'error': '文件夹不存在'}), 404
    
    # 检查权限（创建者或团队领导可以删除）
    if folder.created_by != current_user_id and current_user.role != 'leader':
        return jsonify({'error': '没有权限删除此文件夹'}), 403
    
    try:
        db.session.delete(folder)
        db.session.commit()
        return jsonify({'message': '文件夹删除成功'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '删除文件夹失败'}), 500

# ========== 项目管理API ==========

# 获取所有项目
@app.route('/api/projects', methods=['GET'])
@jwt_required()
def get_projects():
    folder_id = request.args.get('folder_id')
    if folder_id:
        projects = Project.query.filter_by(folder_id=folder_id).all()
    else:
        projects = Project.query.all()
    return jsonify([project.to_dict() for project in projects]), 200

# 创建项目
@app.route('/api/projects', methods=['POST'])
@jwt_required()
def create_project():
    current_user_id = int(get_jwt_identity())
    data = request.get_json()
    
    if not data or not data.get('name') or not data.get('folder_id'):
        return jsonify({'error': '项目名称和文件夹ID不能为空'}), 400
    
    # 检查文件夹是否存在
    folder = Folder.query.get(data['folder_id'])
    if not folder:
        return jsonify({'error': '指定的文件夹不存在'}), 404
    
    project = Project(
        name=data['name'],
        description=data.get('description', ''),
        folder_id=data['folder_id'],
        created_by=current_user_id,
        status=data.get('status', 'pending'),
        priority=data.get('priority', 'medium'),
        start_date=datetime.strptime(data['start_date'], '%Y-%m-%d').date() if data.get('start_date') else None,
        end_date=datetime.strptime(data['end_date'], '%Y-%m-%d').date() if data.get('end_date') else None
    )
    
    # 添加负责人
    manager_ids = data.get('manager_ids', [])
    if manager_ids:
        managers = User.query.filter(User.id.in_(manager_ids)).all()
        project.managers = managers
    
    try:
        db.session.add(project)
        db.session.commit()
        return jsonify(project.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '创建项目失败'}), 500

# 更新项目
@app.route('/api/projects/<int:project_id>', methods=['PUT'])
@jwt_required()
def update_project(project_id):
    current_user_id = int(get_jwt_identity())
    project = Project.query.get(project_id)
    
    if not project:
        return jsonify({'error': '项目不存在'}), 404
    
    # 检查权限（只有创建者可以修改）
    if project.created_by != current_user_id:
        return jsonify({'error': '没有权限修改此项目'}), 403
    
    data = request.get_json()
    if not data:
        return jsonify({'error': '请求数据不能为空'}), 400
    
    if 'name' in data:
        project.name = data['name']
    if 'description' in data:
        project.description = data['description']
    if 'status' in data:
        project.status = data['status']
    if 'priority' in data:
        project.priority = data['priority']
    if 'start_date' in data:
        project.start_date = datetime.strptime(data['start_date'], '%Y-%m-%d').date() if data['start_date'] else None
    if 'end_date' in data:
        project.end_date = datetime.strptime(data['end_date'], '%Y-%m-%d').date() if data['end_date'] else None
    
    # 更新负责人
    if 'manager_ids' in data:
        manager_ids = data['manager_ids']
        if manager_ids:
            managers = User.query.filter(User.id.in_(manager_ids)).all()
            project.managers = managers
        else:
            project.managers = []
    
    try:
        db.session.commit()
        return jsonify(project.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '更新项目失败'}), 500

# 删除项目
@app.route('/api/projects/<int:project_id>', methods=['DELETE'])
@jwt_required()
def delete_project(project_id):
    current_user_id = int(get_jwt_identity())
    current_user = User.query.get(current_user_id)
    project = Project.query.get(project_id)
    
    if not project:
        return jsonify({'error': '项目不存在'}), 404
    
    # 检查权限（创建者或团队领导可以删除）
    if project.created_by != current_user_id and current_user.role != 'leader':
        return jsonify({'error': '没有权限删除此项目'}), 403
    
    try:
        db.session.delete(project)
        db.session.commit()
        return jsonify({'message': '项目删除成功'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '删除项目失败'}), 500

# ========== 任务管理API ==========

# 获取所有任务
@app.route('/api/tasks', methods=['GET'])
@jwt_required()
def get_tasks():
    project_id = request.args.get('project_id')
    assigned_to = request.args.get('assigned_to')
    status = request.args.get('status')
    
    query = Task.query
    
    if project_id:
        query = query.filter_by(project_id=project_id)
    if assigned_to:
        query = query.filter_by(assigned_to=assigned_to)
    if status:
        query = query.filter_by(status=status)
    
    tasks = query.all()
    return jsonify([task.to_dict() for task in tasks]), 200

# 创建任务
@app.route('/api/tasks', methods=['POST'])
@jwt_required()
def create_task():
    current_user_id = int(get_jwt_identity())
    data = request.get_json()
    
    if not data or not data.get('title') or not data.get('project_id'):
        return jsonify({'error': '任务标题和项目ID不能为空'}), 400
    
    # 检查项目是否存在
    project = Project.query.get(data['project_id'])
    if not project:
        return jsonify({'error': '指定的项目不存在'}), 404
    
    # 检查被分配用户是否存在
    assigned_to = data.get('assigned_to')
    if assigned_to:
        assignee = User.query.get(assigned_to)
        if not assignee:
            return jsonify({'error': '指定的用户不存在'}), 404
    
    task = Task(
        title=data['title'],
        description=data.get('description', ''),
        project_id=data['project_id'],
        assigned_to=assigned_to,
        created_by=current_user_id,
        status=data.get('status', 'pending'),
        priority=data.get('priority', 'medium'),
        due_date=datetime.strptime(data['due_date'], '%Y-%m-%d').date() if data.get('due_date') else None
    )
    
    try:
        db.session.add(task)
        db.session.commit()
        return jsonify(task.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '创建任务失败'}), 500

# 更新任务
@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
@jwt_required()
def update_task(task_id):
    current_user_id = int(get_jwt_identity())
    task = Task.query.get(task_id)
    
    if not task:
        return jsonify({'error': '任务不存在'}), 404
    
    # 检查权限（创建者或被分配者可以修改）
    if task.created_by != current_user_id and task.assigned_to != current_user_id:
        return jsonify({'error': '没有权限修改此任务'}), 403
    
    data = request.get_json()
    if not data:
        return jsonify({'error': '请求数据不能为空'}), 400
    
    if 'title' in data:
        task.title = data['title']
    if 'description' in data:
        task.description = data['description']
    if 'status' in data:
        task.status = data['status']
        # 如果状态改为已完成，记录完成时间
        if data['status'] == 'completed' and task.status != 'completed':
            task.completed_at = datetime.utcnow()
        elif data['status'] != 'completed':
            task.completed_at = None
    if 'priority' in data:
        task.priority = data['priority']
    if 'due_date' in data:
        task.due_date = datetime.strptime(data['due_date'], '%Y-%m-%d').date() if data['due_date'] else None
    if 'assigned_to' in data:
        # 检查被分配用户是否存在
        if data['assigned_to']:
            assignee = User.query.get(data['assigned_to'])
            if not assignee:
                return jsonify({'error': '指定的用户不存在'}), 404
        task.assigned_to = data['assigned_to']
    
    try:
        db.session.commit()
        return jsonify(task.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '更新任务失败'}), 500

# 删除任务
@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
@jwt_required()
def delete_task(task_id):
    current_user_id = int(get_jwt_identity())
    task = Task.query.get(task_id)
    
    if not task:
        return jsonify({'error': '任务不存在'}), 404
    
    # 检查权限（只有创建者可以删除）
    if task.created_by != current_user_id:
        return jsonify({'error': '没有权限删除此任务'}), 403
    
    try:
        db.session.delete(task)
        db.session.commit()
        return jsonify({'message': '任务删除成功'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '删除任务失败'}), 500

# 获取统计数据
@app.route('/api/stats', methods=['GET'])
@jwt_required()
def get_stats():
    current_user_id = int(get_jwt_identity())
    
    # 统计项目数量
    total_projects = Project.query.count()
    
    # 统计任务数量
    total_tasks = Task.query.count()
    pending_tasks = Task.query.filter_by(status='pending').count()
    in_progress_tasks = Task.query.filter_by(status='in_progress').count()
    completed_tasks = Task.query.filter_by(status='completed').count()
    
    # 获取团队成员
    team_members = User.query.all()
    
    return jsonify({
        'totalProjects': total_projects,
        'totalTasks': total_tasks,
        'pendingTasks': pending_tasks,
        'inProgressTasks': in_progress_tasks,
        'completedTasks': completed_tasks,
        'teamMembers': [member.to_dict() for member in team_members]
    }), 200

# 获取项目时间轴数据
@app.route('/api/timeline/projects', methods=['GET'])
@jwt_required()
def get_projects_timeline():
    # 获取查询参数
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    # 构建查询
    query = Project.query
    
    # 如果提供了日期范围，则过滤
    if start_date:
        try:
            start_date_obj = datetime.strptime(start_date, '%Y-%m-%d')
            query = query.filter(Project.created_at >= start_date_obj)
        except ValueError:
            return jsonify({'error': '开始日期格式错误，请使用YYYY-MM-DD格式'}), 400
    
    if end_date:
        try:
            end_date_obj = datetime.strptime(end_date, '%Y-%m-%d')
            # 设置为当天的23:59:59
            end_date_obj = end_date_obj.replace(hour=23, minute=59, second=59)
            query = query.filter(Project.created_at <= end_date_obj)
        except ValueError:
            return jsonify({'error': '结束日期格式错误，请使用YYYY-MM-DD格式'}), 400
    
    # 按创建时间排序
    projects = query.order_by(Project.created_at.asc()).all()
    
    # 按月份分组统计
    timeline_data = {}
    for project in projects:
        month_key = project.created_at.strftime('%Y-%m')
        if month_key not in timeline_data:
            timeline_data[month_key] = {
                'month': month_key,
                'count': 0,
                'projects': []
            }
        timeline_data[month_key]['count'] += 1
        timeline_data[month_key]['projects'].append({
            'id': project.id,
            'name': project.name,
            'status': project.status,
            'priority': project.priority,
            'created_at': project.created_at.isoformat(),
            'managers': [manager.name for manager in project.managers],
            'folder_name': project.folder.name
        })
    
    # 转换为列表并排序
    timeline_list = sorted(timeline_data.values(), key=lambda x: x['month'])
    
    return jsonify({
        'timeline': timeline_list,
        'total_count': len(projects),
        'date_range': {
            'start': start_date,
            'end': end_date
        }
    }), 200

# 获取任务时间轴数据
@app.route('/api/timeline/tasks', methods=['GET'])
@jwt_required()
def get_tasks_timeline():
    # 获取查询参数
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    # 构建查询
    query = Task.query
    
    # 如果提供了日期范围，则过滤
    if start_date:
        try:
            start_date_obj = datetime.strptime(start_date, '%Y-%m-%d')
            query = query.filter(Task.created_at >= start_date_obj)
        except ValueError:
            return jsonify({'error': '开始日期格式错误，请使用YYYY-MM-DD格式'}), 400
    
    if end_date:
        try:
            end_date_obj = datetime.strptime(end_date, '%Y-%m-%d')
            # 设置为当天的23:59:59
            end_date_obj = end_date_obj.replace(hour=23, minute=59, second=59)
            query = query.filter(Task.created_at <= end_date_obj)
        except ValueError:
            return jsonify({'error': '结束日期格式错误，请使用YYYY-MM-DD格式'}), 400
    
    # 按创建时间排序
    tasks = query.order_by(Task.created_at.asc()).all()
    
    # 按月份分组统计
    timeline_data = {}
    for task in tasks:
        month_key = task.created_at.strftime('%Y-%m')
        if month_key not in timeline_data:
            timeline_data[month_key] = {
                'month': month_key,
                'count': 0,
                'tasks': []
            }
        timeline_data[month_key]['count'] += 1
        timeline_data[month_key]['tasks'].append({
            'id': task.id,
            'title': task.title,
            'status': task.status,
            'priority': task.priority,
            'created_at': task.created_at.isoformat(),
            'completed_at': task.completed_at.isoformat() if task.completed_at else None,
            'creator_name': task.creator.name,
            'assignee_name': task.assignee.name if task.assignee else None,
            'project_name': task.project.name
        })
    
    # 转换为列表并排序
    timeline_list = sorted(timeline_data.values(), key=lambda x: x['month'])
    
    return jsonify({
        'timeline': timeline_list,
        'total_count': len(tasks),
        'date_range': {
            'start': start_date,
            'end': end_date
        }
    }), 200

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5001)