"""
高级任务调度器 - 支持智能调度、任务依赖管理和资源优化
"""

import asyncio
import time
import threading
from typing import Any, Dict, List, Optional, Set, Callable, Tuple
from dataclasses import dataclass, field
from enum import Enum
from collections import defaultdict, deque
import heapq
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import psutil

from .config import ConfigManager
from ..utils.logger import Logger


class TaskPriority(Enum):
    """任务优先级枚举"""
    CRITICAL = 0
    HIGH = 1
    NORMAL = 2
    LOW = 3
    IDLE = 4


class TaskStatus(Enum):
    """任务状态枚举"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    BLOCKED = "blocked"


@dataclass
class TaskNode:
    """任务节点"""
    task_id: str
    task_name: str
    priority: TaskPriority
    dependencies: Set[str] = field(default_factory=set)
    dependents: Set[str] = field(default_factory=set)
    estimated_duration: float = 0.0
    resource_requirements: Dict[str, Any] = field(default_factory=dict)
    timeout: Optional[float] = None
    retry_count: int = 0
    max_retries: int = 3
    tags: Set[str] = field(default_factory=set)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ExecutionContext:
    """执行上下文"""
    task_id: str
    start_time: float
    worker_id: str
    resources_allocated: Dict[str, Any]
    context_data: Dict[str, Any] = field(default_factory=dict)


class AdvancedScheduler:
    """
    高级任务调度器 - 支持智能调度、任务依赖管理和资源优化
    """
    
    def __init__(self, config_manager: ConfigManager):
        """
        初始化高级调度器
        
        Args:
            config_manager: 配置管理器实例
        """
        self.config_manager = config_manager
        self.logger = Logger.get_logger(__name__)
        
        # 调度配置
        self.max_workers = self.config_manager.get("scheduler.max_workers", 4)
        self.max_concurrent_tasks = self.config_manager.get("scheduler.max_concurrent_tasks", 10)
        self.enable_resource_optimization = self.config_manager.get("scheduler.enable_resource_optimization", True)
        self.enable_ai_optimization = self.config_manager.get("scheduler.enable_ai_optimization", False)
        
        # 任务存储
        self.tasks: Dict[str, TaskNode] = {}
        self.task_queue: List[Tuple[int, float, str]] = []  # (priority, timestamp, task_id)
        self.running_tasks: Dict[str, ExecutionContext] = {}
        self.completed_tasks: Dict[str, Dict[str, Any]] = {}
        self.failed_tasks: Dict[str, Dict[str, Any]] = {}
        
        # 依赖图
        self.dependency_graph: Dict[str, Set[str]] = defaultdict(set)
        self.reverse_dependency_graph: Dict[str, Set[str]] = defaultdict(set)
        
        # 执行器
        self.thread_executor = ThreadPoolExecutor(max_workers=self.max_workers)
        self.process_executor = ProcessPoolExecutor(max_workers=max(1, self.max_workers // 2))
        
        # 调度状态
        self._running = False
        self._scheduler_thread = None
        self._resource_monitor_thread = None
        
        # 资源监控
        self.system_resources = self._get_system_resources()
        self.resource_usage_history = deque(maxlen=100)
        
        # 性能指标
        self.performance_metrics = {
            "total_tasks_executed": 0,
            "successful_tasks": 0,
            "failed_tasks": 0,
            "average_execution_time": 0.0,
            "resource_efficiency": 0.0
        }
    
    def add_task(self, task_id: str, task_name: str, priority: TaskPriority = TaskPriority.NORMAL,
                 dependencies: Optional[List[str]] = None, estimated_duration: float = 0.0,
                 resource_requirements: Optional[Dict[str, Any]] = None, timeout: Optional[float] = None,
                 tags: Optional[List[str]] = None, metadata: Optional[Dict[str, Any]] = None) -> bool:
        """
        添加任务到调度器
        
        Args:
            task_id: 任务唯一标识
            task_name: 任务名称
            priority: 任务优先级
            dependencies: 依赖任务列表
            estimated_duration: 预估执行时间
            resource_requirements: 资源需求
            timeout: 超时时间
            tags: 任务标签
            metadata: 任务元数据
            
        Returns:
            bool: 添加是否成功
        """
        try:
            if task_id in self.tasks:
                self.logger.warning(f"任务 {task_id} 已存在")
                return False
            
            # 创建任务节点
            task_node = TaskNode(
                task_id=task_id,
                task_name=task_name,
                priority=priority,
                dependencies=set(dependencies or []),
                estimated_duration=estimated_duration,
                resource_requirements=resource_requirements or {},
                timeout=timeout,
                tags=set(tags or []),
                metadata=metadata or {}
            )
            
            # 验证依赖关系
            if not self._validate_dependencies(task_node):
                self.logger.error(f"任务 {task_id} 依赖关系无效")
                return False
            
            # 添加到任务存储
            self.tasks[task_id] = task_node
            
            # 更新依赖图
            self._update_dependency_graph(task_node)
            
            # 添加到优先级队列
            self._add_to_queue(task_node)
            
            self.logger.info(f"任务 {task_id} 添加成功")
            return True
            
        except Exception as e:
            self.logger.error(f"添加任务 {task_id} 失败: {e}")
            return False
    
    def remove_task(self, task_id: str) -> bool:
        """
        移除任务
        
        Args:
            task_id: 任务标识
            
        Returns:
            bool: 移除是否成功
        """
        try:
            if task_id not in self.tasks:
                return False
            
            # 检查任务是否正在运行
            if task_id in self.running_tasks:
                self.logger.warning(f"无法移除正在运行的任务: {task_id}")
                return False
            
            # 移除任务
            task_node = self.tasks[task_id]
            
            # 更新依赖图
            self._remove_from_dependency_graph(task_node)
            
            # 从队列中移除
            self._remove_from_queue(task_id)
            
            # 从存储中移除
            del self.tasks[task_id]
            
            self.logger.info(f"任务 {task_id} 移除成功")
            return True
            
        except Exception as e:
            self.logger.error(f"移除任务 {task_id} 失败: {e}")
            return False
    
    def update_task_priority(self, task_id: str, new_priority: TaskPriority) -> bool:
        """
        更新任务优先级
        
        Args:
            task_id: 任务标识
            new_priority: 新优先级
            
        Returns:
            bool: 更新是否成功
        """
        try:
            if task_id not in self.tasks:
                return False
            
            task_node = self.tasks[task_id]
            old_priority = task_node.priority
            
            if old_priority == new_priority:
                return True
            
            # 更新优先级
            task_node.priority = new_priority
            
            # 重新添加到队列
            self._remove_from_queue(task_id)
            self._add_to_queue(task_node)
            
            self.logger.info(f"任务 {task_id} 优先级从 {old_priority} 更新为 {new_priority}")
            return True
            
        except Exception as e:
            self.logger.error(f"更新任务 {task_id} 优先级失败: {e}")
            return False
    
    def get_task_status(self, task_id: str) -> Optional[TaskStatus]:
        """
        获取任务状态
        
        Args:
            task_id: 任务标识
            
        Returns:
            Optional[TaskStatus]: 任务状态
        """
        if task_id in self.running_tasks:
            return TaskStatus.RUNNING
        elif task_id in self.completed_tasks:
            return TaskStatus.COMPLETED
        elif task_id in self.failed_tasks:
            return TaskStatus.FAILED
        elif task_id in self.tasks:
            # 检查是否被阻塞
            if self._is_task_blocked(task_id):
                return TaskStatus.BLOCKED
            else:
                return TaskStatus.PENDING
        return None
    
    def get_ready_tasks(self) -> List[TaskNode]:
        """
        获取可以执行的任务列表
        
        Returns:
            List[TaskNode]: 就绪任务列表
        """
        ready_tasks = []
        
        for task_id, task_node in self.tasks.items():
            if (task_id not in self.running_tasks and 
                task_id not in self.completed_tasks and
                task_id not in self.failed_tasks and
                not self._is_task_blocked(task_id) and
                self._can_allocate_resources(task_node)):
                ready_tasks.append(task_node)
        
        # 按优先级排序
        ready_tasks.sort(key=lambda x: (x.priority.value, x.estimated_duration))
        
        return ready_tasks
    
    def start(self) -> bool:
        """
        启动调度器
        
        Returns:
            bool: 启动是否成功
        """
        try:
            if self._running:
                return True
            
            self.logger.info("启动高级任务调度器...")
            
            # 启动调度线程
            self._scheduler_thread = threading.Thread(target=self._scheduler_loop, daemon=True)
            self._scheduler_thread.start()
            
            # 启动资源监控线程
            if self.enable_resource_optimization:
                self._resource_monitor_thread = threading.Thread(target=self._resource_monitor_loop, daemon=True)
                self._resource_monitor_thread.start()
            
            self._running = True
            self.logger.info("高级任务调度器启动成功")
            return True
            
        except Exception as e:
            self.logger.error(f"启动调度器失败: {e}")
            return False
    
    def stop(self) -> bool:
        """
        停止调度器
        
        Returns:
            bool: 停止是否成功
        """
        try:
            if not self._running:
                return True
            
            self.logger.info("停止高级任务调度器...")
            
            self._running = False
            
            # 等待线程结束
            if self._scheduler_thread and self._scheduler_thread.is_alive():
                self._scheduler_thread.join(timeout=5)
            
            if self._resource_monitor_thread and self._resource_monitor_thread.is_alive():
                self._resource_monitor_thread.join(timeout=5)
            
            # 关闭执行器
            self.thread_executor.shutdown(wait=False)
            self.process_executor.shutdown(wait=False)
            
            self.logger.info("高级任务调度器已停止")
            return True
            
        except Exception as e:
            self.logger.error(f"停止调度器失败: {e}")
            return False
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """
        获取性能指标
        
        Returns:
            Dict[str, Any]: 性能指标字典
        """
        return self.performance_metrics.copy()
    
    def _validate_dependencies(self, task_node: TaskNode) -> bool:
        """验证任务依赖关系"""
        for dep_id in task_node.dependencies:
            if dep_id not in self.tasks:
                self.logger.error(f"依赖任务 {dep_id} 不存在")
                return False
        
        # 检查循环依赖
        if self._has_circular_dependency(task_node.task_id):
            self.logger.error(f"任务 {task_node.task_id} 存在循环依赖")
            return False
        
        return True
    
    def _has_circular_dependency(self, task_id: str, visited: Optional[Set[str]] = None, 
                                rec_stack: Optional[Set[str]] = None) -> bool:
        """检查是否存在循环依赖"""
        if visited is None:
            visited = set()
        if rec_stack is None:
            rec_stack = set()
        
        if task_id in rec_stack:
            return True
        
        if task_id in visited:
            return False
        
        visited.add(task_id)
        rec_stack.add(task_id)
        
        task_node = self.tasks.get(task_id)
        if task_node:
            for dep_id in task_node.dependencies:
                if self._has_circular_dependency(dep_id, visited, rec_stack):
                    return True
        
        rec_stack.remove(task_id)
        return False
    
    def _update_dependency_graph(self, task_node: TaskNode) -> None:
        """更新依赖图"""
        # 添加依赖关系
        for dep_id in task_node.dependencies:
            self.dependency_graph[task_node.task_id].add(dep_id)
            self.reverse_dependency_graph[dep_id].add(task_node.task_id)
    
    def _remove_from_dependency_graph(self, task_node: TaskNode) -> None:
        """从依赖图中移除任务"""
        # 移除依赖关系
        if task_node.task_id in self.dependency_graph:
            del self.dependency_graph[task_node.task_id]
        
        # 从反向依赖图中移除
        for dep_id in task_node.dependencies:
            if dep_id in self.reverse_dependency_graph:
                self.reverse_dependency_graph[dep_id].discard(task_node.task_id)
                if not self.reverse_dependency_graph[dep_id]:
                    del self.reverse_dependency_graph[dep_id]
    
    def _add_to_queue(self, task_node: TaskNode) -> None:
        """添加任务到优先级队列"""
        timestamp = time.time()
        heapq.heappush(self.task_queue, (task_node.priority.value, timestamp, task_node.task_id))
    
    def _remove_from_queue(self, task_id: str) -> None:
        """从队列中移除任务"""
        # 重建队列，排除指定任务
        new_queue = []
        for priority, timestamp, tid in self.task_queue:
            if tid != task_id:
                new_queue.append((priority, timestamp, tid))
        
        heapq.heapify(new_queue)
        self.task_queue = new_queue
    
    def _is_task_blocked(self, task_id: str) -> bool:
        """检查任务是否被阻塞"""
        task_node = self.tasks.get(task_id)
        if not task_node:
            return False
        
        for dep_id in task_node.dependencies:
            if dep_id not in self.completed_tasks:
                return True
        
        return False
    
    def _can_allocate_resources(self, task_node: TaskNode) -> bool:
        """检查是否可以分配资源"""
        if not self.enable_resource_optimization:
            return True
        
        requirements = task_node.resource_requirements
        
        # 检查CPU
        if 'cpu_percent' in requirements:
            current_cpu = psutil.cpu_percent(interval=0.1)
            if current_cpu + requirements['cpu_percent'] > 90:
                return False
        
        # 检查内存
        if 'memory_mb' in requirements:
            memory = psutil.virtual_memory()
            available_mb = memory.available / (1024 * 1024)
            if available_mb < requirements['memory_mb']:
                return False
        
        # 检查磁盘空间
        if 'disk_mb' in requirements:
            disk = psutil.disk_usage('/')
            available_mb = disk.free / (1024 * 1024)
            if available_mb < requirements['disk_mb']:
                return False
        
        return True
    
    def _scheduler_loop(self) -> None:
        """调度器主循环"""
        while self._running:
            try:
                # 获取就绪任务
                ready_tasks = self.get_ready_tasks()
                
                # 检查是否可以启动新任务
                if len(self.running_tasks) < self.max_concurrent_tasks and ready_tasks:
                    task_node = ready_tasks[0]
                    
                    # 启动任务
                    if self._start_task(task_node):
                        self.logger.debug(f"启动任务: {task_node.task_id}")
                
                # 检查超时任务
                self._check_timeout_tasks()
                
                # 短暂休眠
                time.sleep(0.1)
                
            except Exception as e:
                self.logger.error(f"调度器循环错误: {e}")
                time.sleep(1)
    
    def _resource_monitor_loop(self) -> None:
        """资源监控循环"""
        while self._running:
            try:
                # 更新系统资源信息
                self.system_resources = self._get_system_resources()
                
                # 记录资源使用历史
                self.resource_usage_history.append({
                    'timestamp': time.time(),
                    'cpu_percent': self.system_resources['cpu_percent'],
                    'memory_percent': self.system_resources['memory_percent'],
                    'disk_percent': self.system_resources['disk_percent']
                })
                
                # 资源使用率过高时，暂停新任务启动
                if (self.system_resources['cpu_percent'] > 90 or 
                    self.system_resources['memory_percent'] > 90):
                    self.logger.warning("系统资源使用率过高，暂停新任务启动")
                
                time.sleep(5)  # 每5秒检查一次
                
            except Exception as e:
                self.logger.error(f"资源监控错误: {e}")
                time.sleep(10)
    
    def _start_task(self, task_node: TaskNode) -> bool:
        """启动任务"""
        try:
            # 分配资源
            allocated_resources = self._allocate_resources(task_node)
            if not allocated_resources:
                return False
            
            # 创建执行上下文
            execution_context = ExecutionContext(
                task_id=task_node.task_id,
                start_time=time.time(),
                worker_id=f"worker_{len(self.running_tasks)}",
                resources_allocated=allocated_resources
            )
            
            # 添加到运行任务列表
            self.running_tasks[task_node.task_id] = execution_context
            
            # 启动任务执行
            future = self.thread_executor.submit(self._execute_task, task_node, execution_context)
            future.add_done_callback(lambda f: self._on_task_completed(task_node.task_id, f))
            
            return True
            
        except Exception as e:
            self.logger.error(f"启动任务 {task_node.task_id} 失败: {e}")
            return False
    
    def _execute_task(self, task_node: TaskNode, context: ExecutionContext) -> Dict[str, Any]:
        """执行任务"""
        try:
            start_time = time.time()
            
            # 这里应该调用实际的插件执行逻辑
            # 目前只是模拟执行
            time.sleep(min(task_node.estimated_duration, 1.0))
            
            execution_time = time.time() - start_time
            
            return {
                "success": True,
                "execution_time": execution_time,
                "result": f"任务 {task_node.task_name} 执行完成"
            }
            
        except Exception as e:
            return {
                "success": False,
                "execution_time": time.time() - context.start_time,
                "error": str(e)
            }
    
    def _on_task_completed(self, task_id: str, future) -> None:
        """任务完成回调"""
        try:
            # 获取执行结果
            result = future.result()
            
            # 释放资源
            if task_id in self.running_tasks:
                context = self.running_tasks[task_id]
                self._release_resources(context.resources_allocated)
                del self.running_tasks[task_id]
            
            # 记录结果
            if result["success"]:
                self.completed_tasks[task_id] = result
                self.performance_metrics["successful_tasks"] += 1
            else:
                self.failed_tasks[task_id] = result
                self.performance_metrics["failed_tasks"] += 1
            
            self.performance_metrics["total_tasks_executed"] += 1
            
            # 更新性能指标
            self._update_performance_metrics()
            
            # 检查依赖任务是否可以启动
            self._check_dependent_tasks(task_id)
            
            self.logger.info(f"任务 {task_id} 执行完成: {'成功' if result['success'] else '失败'}")
            
        except Exception as e:
            self.logger.error(f"处理任务完成回调失败: {e}")
    
    def _allocate_resources(self, task_node: TaskNode) -> Optional[Dict[str, Any]]:
        """分配资源"""
        if not self.enable_resource_optimization:
            return {"allocated": True}
        
        requirements = task_node.resource_requirements
        
        allocated = {}
        
        # 分配CPU
        if 'cpu_percent' in requirements:
            if self.system_resources['cpu_percent'] + requirements['cpu_percent'] > 90:
                return None
            allocated['cpu_percent'] = requirements['cpu_percent']
        
        # 分配内存
        if 'memory_mb' in requirements:
            memory = psutil.virtual_memory()
            available_mb = memory.available / (1024 * 1024)
            if available_mb < requirements['memory_mb']:
                return None
            allocated['memory_mb'] = requirements['memory_mb']
        
        # 分配磁盘空间
        if 'disk_mb' in requirements:
            disk = psutil.disk_usage('/')
            available_mb = disk.free / (1024 * 1024)
            if available_mb < requirements['disk_mb']:
                return None
            allocated['disk_mb'] = requirements['disk_mb']
        
        return allocated
    
    def _release_resources(self, allocated_resources: Dict[str, Any]) -> None:
        """释放资源"""
        # 目前只是标记释放，实际资源管理需要更复杂的实现
        pass
    
    def _check_timeout_tasks(self) -> None:
        """检查超时任务"""
        current_time = time.time()
        timeout_tasks = []
        
        for task_id, context in self.running_tasks.items():
            task_node = self.tasks.get(task_id)
            if task_node and task_node.timeout:
                if current_time - context.start_time > task_node.timeout:
                    timeout_tasks.append(task_id)
        
        for task_id in timeout_tasks:
            self.logger.warning(f"任务 {task_id} 超时，强制停止")
            self._force_stop_task(task_id)
    
    def _force_stop_task(self, task_id: str) -> None:
        """强制停止任务"""
        if task_id in self.running_tasks:
            context = self.running_tasks[task_id]
            self._release_resources(context.resources_allocated)
            del self.running_tasks[task_id]
            
            # 标记为失败
            self.failed_tasks[task_id] = {
                "success": False,
                "error": "任务超时",
                "execution_time": time.time() - context.start_time
            }
    
    def _check_dependent_tasks(self, completed_task_id: str) -> None:
        """检查依赖任务是否可以启动"""
        dependent_tasks = self.reverse_dependency_graph.get(completed_task_id, set())
        
        for dep_task_id in dependent_tasks:
            if not self._is_task_blocked(dep_task_id):
                # 依赖任务可以启动，重新添加到队列
                task_node = self.tasks.get(dep_task_id)
                if task_node:
                    self._add_to_queue(task_node)
    
    def _get_system_resources(self) -> Dict[str, Any]:
        """获取系统资源信息"""
        try:
            return {
                "cpu_percent": psutil.cpu_percent(interval=0.1),
                "memory_percent": psutil.virtual_memory().percent,
                "disk_percent": psutil.disk_usage('/').percent
            }
        except Exception:
            return {
                "cpu_percent": 0,
                "memory_percent": 0,
                "disk_percent": 0
            }
    
    def _update_performance_metrics(self) -> None:
        """更新性能指标"""
        if self.performance_metrics["total_tasks_executed"] > 0:
            # 计算平均执行时间
            total_time = sum(
                task.get("execution_time", 0) 
                for task in self.completed_tasks.values()
            )
            self.performance_metrics["average_execution_time"] = (
                total_time / self.performance_metrics["successful_tasks"]
                if self.performance_metrics["successful_tasks"] > 0 else 0
            )
            
            # 计算资源效率
            success_rate = (
                self.performance_metrics["successful_tasks"] / 
                self.performance_metrics["total_tasks_executed"]
            )
            self.performance_metrics["resource_efficiency"] = success_rate
