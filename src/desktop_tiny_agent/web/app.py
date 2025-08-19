"""
Web 管理界面 - Desktop Tiny Agent 的 Web 管理面板
"""

import json
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from flask_socketio import SocketIO, emit
import threading
import queue

from ..core.agent import Agent
from ..core.config import ConfigManager
from ..core.ai_enhancer import AIEnhancer
from ..core.advanced_scheduler import AdvancedScheduler, TaskPriority, TaskStatus
from ..utils.logger import Logger


class WebManager:
    """
    Web 管理器 - 提供 Web 界面管理功能
    """
    
    def __init__(self, config_manager: ConfigManager):
        """
        初始化 Web 管理器
        
        Args:
            config_manager: 配置管理器实例
        """
        self.config_manager = config_manager
        self.logger = Logger.get_logger(__name__)
        
        # 创建 Flask 应用
        self.app = Flask(__name__)
        self.app.secret_key = self.config_manager.get("web.secret_key", "desktop-tiny-agent-secret")
        
        # 创建 SocketIO 实例
        self.socketio = SocketIO(self.app, cors_allowed_origins="*")
        
        # 核心组件
        self.agent = None
        self.ai_enhancer = None
        self.advanced_scheduler = None
        
        # 实时数据队列
        self.realtime_data_queue = queue.Queue()
        
        # 设置路由
        self._setup_routes()
        self._setup_socketio_events()
        
        # 启动实时数据更新线程
        self._start_realtime_updates()
    
    def _setup_routes(self):
        """设置 Web 路由"""
        
        @self.app.route('/')
        def index():
            """主页"""
            return render_template('index.html')
        
        @self.app.route('/dashboard')
        def dashboard():
            """仪表板"""
            if not self.agent:
                return redirect(url_for('connect'))
            
            # 获取系统状态
            status = self.agent.get_status()
            plugins = self.agent.list_plugins()
            tasks = self.agent.list_tasks()
            
            # 获取调度器性能指标
            scheduler_metrics = {}
            if self.advanced_scheduler:
                scheduler_metrics = self.advanced_scheduler.get_performance_metrics()
            
            return render_template('dashboard.html', 
                                status=status, 
                                plugins=plugins, 
                                tasks=tasks,
                                scheduler_metrics=scheduler_metrics)
        
        @self.route('/plugins')
        def plugins():
            """插件管理页面"""
            if not self.agent:
                return redirect(url_for('connect'))
            
            plugins = self.agent.list_plugins()
            return render_template('plugins.html', plugins=plugins)
        
        @self.app.route('/tasks')
        def tasks():
            """任务管理页面"""
            if not self.agent:
                return redirect(url_for('connect'))
            
            # 获取所有任务状态
            all_tasks = {}
            if self.advanced_scheduler:
                for task_id in self.advanced_scheduler.tasks:
                    status = self.advanced_scheduler.get_task_status(task_id)
                    all_tasks[task_id] = {
                        'id': task_id,
                        'name': self.advanced_scheduler.tasks[task_id].task_name,
                        'status': status.value if status else 'unknown',
                        'priority': self.advanced_scheduler.tasks[task_id].priority.value,
                        'estimated_duration': self.advanced_scheduler.tasks[task_id].estimated_duration
                    }
            
            return render_template('tasks.html', tasks=all_tasks)
        
        @self.app.route('/ai')
        def ai():
            """AI 增强功能页面"""
            if not self.agent:
                return redirect(url_for('connect'))
            
            # 获取 AI 推荐
            recommendations = []
            if self.ai_enhancer:
                recommendations = self.ai_enhancer.recommend_tasks()
            
            return render_template('ai.html', recommendations=recommendations)
        
        @self.app.route('/connect', methods=['GET', 'POST'])
        def connect():
            """连接到代理"""
            if request.method == 'POST':
                config_path = request.form.get('config_path', '')
                
                try:
                    # 创建代理实例
                    self.agent = Agent(config_path if config_path else None)
                    
                    # 初始化 AI 增强器
                    self.ai_enhancer = AIEnhancer(self.config_manager)
                    
                    # 初始化高级调度器
                    self.advanced_scheduler = AdvancedScheduler(self.config_manager)
                    
                    flash('成功连接到代理', 'success')
                    return redirect(url_for('dashboard'))
                    
                except Exception as e:
                    flash(f'连接失败: {e}', 'error')
            
            return render_template('connect.html')
        
        @self.app.route('/api/status')
        def api_status():
            """API: 获取状态"""
            if not self.agent:
                return jsonify({'error': '代理未连接'}), 400
            
            status = self.agent.get_status()
            return jsonify(status)
        
        @self.app.route('/api/plugins')
        def api_plugins():
            """API: 获取插件列表"""
            if not self.agent:
                return jsonify({'error': '代理未连接'}), 400
            
            plugins = self.agent.list_plugins()
            return jsonify(plugins)
        
        @self.app.route('/api/tasks')
        def api_tasks():
            """API: 获取任务列表"""
            if not self.agent:
                return jsonify({'error': '代理未连接'}), 400
            
            if not self.advanced_scheduler:
                return jsonify({'error': '高级调度器未初始化'}), 400
            
            # 获取所有任务信息
            tasks_info = []
            for task_id, task_node in self.advanced_scheduler.tasks.items():
                status = self.advanced_scheduler.get_task_status(task_id)
                tasks_info.append({
                    'id': task_id,
                    'name': task_node.task_name,
                    'status': status.value if status else 'unknown',
                    'priority': task_node.priority.value,
                    'estimated_duration': task_node.estimated_duration,
                    'dependencies': list(task_node.dependencies),
                    'tags': list(task_node.tags),
                    'resource_requirements': task_node.resource_requirements
                })
            
            return jsonify(tasks_info)
        
        @self.app.route('/api/tasks', methods=['POST'])
        def api_create_task():
            """API: 创建新任务"""
            if not self.agent:
                return jsonify({'error': '代理未连接'}), 400
            
            if not self.advanced_scheduler:
                return jsonify({'error': '高级调度器未初始化'}), 400
            
            try:
                data = request.get_json()
                
                # 验证必需字段
                required_fields = ['task_id', 'task_name']
                for field in required_fields:
                    if field not in data:
                        return jsonify({'error': f'缺少必需字段: {field}'}), 400
                
                # 创建任务
                success = self.advanced_scheduler.add_task(
                    task_id=data['task_id'],
                    task_name=data['task_name'],
                    priority=TaskPriority(data.get('priority', TaskPriority.NORMAL.value)),
                    dependencies=data.get('dependencies', []),
                    estimated_duration=data.get('estimated_duration', 0.0),
                    resource_requirements=data.get('resource_requirements', {}),
                    timeout=data.get('timeout'),
                    tags=data.get('tags', []),
                    metadata=data.get('metadata', {})
                )
                
                if success:
                    return jsonify({'message': '任务创建成功', 'task_id': data['task_id']})
                else:
                    return jsonify({'error': '任务创建失败'}), 400
                    
            except Exception as e:
                return jsonify({'error': f'创建任务失败: {e}'}), 400
        
        @self.app.route('/api/tasks/<task_id>', methods=['DELETE'])
        def api_delete_task(task_id):
            """API: 删除任务"""
            if not self.agent:
                return jsonify({'error': '代理未连接'}), 400
            
            if not self.advanced_scheduler:
                return jsonify({'error': '高级调度器未初始化'}), 400
            
            success = self.advanced_scheduler.remove_task(task_id)
            
            if success:
                return jsonify({'message': '任务删除成功'})
            else:
                return jsonify({'error': '任务删除失败'}), 400
        
        @self.app.route('/api/tasks/<task_id>/priority', methods=['PUT'])
        def api_update_task_priority(task_id):
            """API: 更新任务优先级"""
            if not self.agent:
                return jsonify({'error': '代理未连接'}), 400
            
            if not self.advanced_scheduler:
                return jsonify({'error': '高级调度器未初始化'}), 400
            
            try:
                data = request.get_json()
                new_priority = TaskPriority(data.get('priority', TaskPriority.NORMAL.value))
                
                success = self.advanced_scheduler.update_task_priority(task_id, new_priority)
                
                if success:
                    return jsonify({'message': '任务优先级更新成功'})
                else:
                    return jsonify({'error': '任务优先级更新失败'}), 400
                    
            except Exception as e:
                return jsonify({'error': f'更新任务优先级失败: {e}'}), 400
        
        @self.app.route('/api/ai/parse', methods=['POST'])
        def api_ai_parse():
            """API: AI 解析自然语言"""
            if not self.agent:
                return jsonify({'error': '代理未连接'}), 400
            
            if not self.ai_enhancer:
                return jsonify({'error': 'AI 增强器未初始化'}), 400
            
            try:
                data = request.get_json()
                user_input = data.get('input', '')
                
                if not user_input:
                    return jsonify({'error': '缺少输入内容'}), 400
                
                # 解析自然语言
                parsed_task = self.ai_enhancer.parse_natural_language(user_input)
                
                return jsonify({
                    'task_type': parsed_task.task_type.value,
                    'task_name': parsed_task.task_name,
                    'parameters': parsed_task.parameters,
                    'confidence': parsed_task.confidence,
                    'suggested_plugins': parsed_task.suggested_plugins,
                    'natural_language': parsed_task.natural_language
                })
                
            except Exception as e:
                return jsonify({'error': f'AI 解析失败: {e}'}), 400
        
        @self.app.route('/api/ai/recommendations')
        def api_ai_recommendations():
            """API: 获取 AI 推荐"""
            if not self.agent:
                return jsonify({'error': '代理未连接'}), 400
            
            if not self.ai_enhancer:
                return jsonify({'error': 'AI 增强器未初始化'}), 400
            
            recommendations = self.ai_enhancer.recommend_tasks()
            return jsonify(recommendations)
        
        @self.app.route('/api/scheduler/metrics')
        def api_scheduler_metrics():
            """API: 获取调度器性能指标"""
            if not self.agent:
                return jsonify({'error': '代理未连接'}), 400
            
            if not self.advanced_scheduler:
                return jsonify({'error': '高级调度器未初始化'}), 400
            
            metrics = self.advanced_scheduler.get_performance_metrics()
            return jsonify(metrics)
        
        @self.app.route('/api/system/resources')
        def api_system_resources():
            """API: 获取系统资源信息"""
            try:
                import psutil
                
                resources = {
                    'cpu_percent': psutil.cpu_percent(interval=0.1),
                    'memory_percent': psutil.virtual_memory().percent,
                    'disk_percent': psutil.disk_usage('/').percent,
                    'timestamp': time.time()
                }
                
                return jsonify(resources)
                
            except ImportError:
                return jsonify({'error': 'psutil 未安装'}), 500
            except Exception as e:
                return jsonify({'error': f'获取系统资源失败: {e}'}), 500
    
    def _setup_socketio_events(self):
        """设置 SocketIO 事件"""
        
        @self.socketio.on('connect')
        def handle_connect():
            """客户端连接事件"""
            self.logger.info(f"客户端连接: {request.sid}")
            emit('connected', {'message': '已连接到 Desktop Tiny Agent'})
        
        @self.socketio.on('disconnect')
        def handle_disconnect():
            """客户端断开连接事件"""
            self.logger.info(f"客户端断开连接: {request.sid}")
        
        @self.socketio.on('subscribe_status')
        def handle_subscribe_status():
            """订阅状态更新事件"""
            self.logger.info(f"客户端 {request.sid} 订阅状态更新")
            # 这里可以实现状态订阅逻辑
    
    def _start_realtime_updates(self):
        """启动实时数据更新线程"""
        def update_loop():
            while True:
                try:
                    # 获取实时数据
                    if self.agent and self.advanced_scheduler:
                        # 系统状态
                        status = self.agent.get_status()
                        
                        # 调度器指标
                        scheduler_metrics = self.advanced_scheduler.get_performance_metrics()
                        
                        # 系统资源
                        try:
                            import psutil
                            resources = {
                                'cpu_percent': psutil.cpu_percent(interval=0.1),
                                'memory_percent': psutil.virtual_memory().percent,
                                'disk_percent': psutil.disk_usage('/').percent,
                                'timestamp': time.time()
                            }
                        except:
                            resources = {}
                        
                        # 发送实时数据
                        realtime_data = {
                            'status': status,
                            'scheduler_metrics': scheduler_metrics,
                            'system_resources': resources,
                            'timestamp': time.time()
                        }
                        
                        self.socketio.emit('realtime_update', realtime_data)
                    
                    time.sleep(2)  # 每2秒更新一次
                    
                except Exception as e:
                    self.logger.error(f"实时数据更新错误: {e}")
                    time.sleep(5)
        
        # 启动更新线程
        update_thread = threading.Thread(target=update_loop, daemon=True)
        update_thread.start()
    
    def start(self, host: str = '0.0.0.0', port: int = 5000, debug: bool = False):
        """
        启动 Web 服务
        
        Args:
            host: 监听主机
            port: 监听端口
            debug: 是否启用调试模式
        """
        try:
            self.logger.info(f"启动 Web 管理界面: http://{host}:{port}")
            
            # 启动 SocketIO
            self.socketio.run(self.app, host=host, port=port, debug=debug)
            
        except Exception as e:
            self.logger.error(f"启动 Web 服务失败: {e}")
    
    def stop(self):
        """停止 Web 服务"""
        try:
            self.logger.info("停止 Web 管理界面")
            # SocketIO 会在主线程结束时自动停止
        except Exception as e:
            self.logger.error(f"停止 Web 服务失败: {e}")


# 创建全局 Web 管理器实例
web_manager = None


def create_web_manager(config_manager: ConfigManager) -> WebManager:
    """
    创建 Web 管理器实例
    
    Args:
        config_manager: 配置管理器实例
        
    Returns:
        WebManager: Web 管理器实例
    """
    global web_manager
    if web_manager is None:
        web_manager = WebManager(config_manager)
    return web_manager


def get_web_manager() -> Optional[WebManager]:
    """
    获取 Web 管理器实例
    
    Returns:
        Optional[WebManager]: Web 管理器实例
    """
    return web_manager
