"""
任务系统 - 支持任务定义、执行和调度的核心组件
"""

import asyncio
import time
from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from typing import Any, Callable, Dict, List, Optional, Union
from dataclasses import dataclass, field
from enum import Enum

from .config import ConfigManager
from ..utils.logger import Logger


class TaskStatus(Enum):
    """任务状态枚举"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskPriority(Enum):
    """任务优先级枚举"""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    CRITICAL = 4


@dataclass
class Task:
    """任务定义类"""
    name: str
    function: Callable
    args: tuple = field(default_factory=tuple)
    kwargs: dict = field(default_factory=dict)
    priority: TaskPriority = TaskPriority.NORMAL
    timeout: Optional[float] = None
    retry_count: int = 0
    max_retries: int = 3
    created_at: datetime = field(default_factory=datetime.now)
    scheduled_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    status: TaskStatus = TaskStatus.PENDING
    result: Any = None
    error: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """初始化后处理"""
        if self.scheduled_at is None:
            self.scheduled_at = self.created_at
    
    def start(self) -> None:
        """开始执行任务"""
        self.status = TaskStatus.RUNNING
        self.started_at = datetime.now()
    
    def complete(self, result: Any) -> None:
        """完成任务"""
        self.status = TaskStatus.COMPLETED
        self.completed_at = datetime.now()
        self.result = result
    
    def fail(self, error: str) -> None:
        """任务失败"""
        self.status = TaskStatus.FAILED
        self.completed_at = datetime.now()
        self.error = error
    
    def cancel(self) -> None:
        """取消任务"""
        self.status = TaskStatus.CANCELLED
        self.completed_at = datetime.now()
    
    def can_retry(self) -> bool:
        """检查是否可以重试"""
        return self.retry_count < self.max_retries and self.status == TaskStatus.FAILED
    
    def retry(self) -> None:
        """重试任务"""
        if self.can_retry():
            self.retry_count += 1
            self.status = TaskStatus.PENDING
            self.started_at = None
            self.completed_at = None
            self.error = None
    
    def get_duration(self) -> Optional[timedelta]:
        """获取任务执行时长"""
        if self.started_at and self.completed_at:
            return self.completed_at - self.started_at
        elif self.started_at:
            return datetime.now() - self.started_at
        return None
    
    def get_info(self) -> Dict[str, Any]:
        """获取任务信息"""
        duration = self.get_duration()
        return {
            "name": self.name,
            "status": self.status.value,
            "priority": self.priority.value,
            "created_at": self.created_at.isoformat(),
            "scheduled_at": self.scheduled_at.isoformat() if self.scheduled_at else None,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "duration": duration.total_seconds() if duration else None,
            "retry_count": self.retry_count,
            "max_retries": self.max_retries,
            "tags": self.tags,
            "metadata": self.metadata
        }


class TaskExecutor:
    """任务执行器"""
    
    def __init__(self):
        """初始化任务执行器"""
        self.logger = Logger.get_logger(__name__)
        self._running = False
        self._tasks: Dict[str, Task] = {}
        self._task_queue: asyncio.Queue = asyncio.Queue()
        self._workers: List[asyncio.Task] = []
        self._max_workers = 4
    
    async def start(self) -> None:
        """启动任务执行器"""
        if self._running:
            return
        
        self._running = True
        self.logger.info("启动任务执行器...")
        
        # 启动工作线程
        for i in range(self._max_workers):
            worker = asyncio.create_task(self._worker(f"worker-{i}"))
            self._workers.append(worker)
        
        self.logger.info(f"任务执行器已启动，工作线程数: {self._max_workers}")
    
    async def stop(self) -> None:
        """停止任务执行器"""
        if not self._running:
            return
        
        self._running = False
        self.logger.info("停止任务执行器...")
        
        # 等待所有工作线程完成
        for worker in self._workers:
            worker.cancel()
        
        await asyncio.gather(*self._workers, return_exceptions=True)
        self._workers.clear()
        
        self.logger.info("任务执行器已停止")
    
    async def submit_task(self, task: Task) -> str:
        """提交任务"""
        task_id = f"{task.name}_{int(time.time())}"
        self._tasks[task_id] = task
        await self._task_queue.put((task_id, task))
        self.logger.info(f"任务已提交: {task_id}")
        return task_id
    
    async def cancel_task(self, task_id: str) -> bool:
        """取消任务"""
        if task_id in self._tasks:
            task = self._tasks[task_id]
            task.cancel()
            self.logger.info(f"任务已取消: {task_id}")
            return True
        return False
    
    def get_task(self, task_id: str) -> Optional[Task]:
        """获取任务"""
        return self._tasks.get(task_id)
    
    def list_tasks(self) -> List[Dict[str, Any]]:
        """列出所有任务"""
        return [task.get_info() for task in self._tasks.values()]
    
    async def _worker(self, worker_name: str) -> None:
        """工作线程函数"""
        self.logger.debug(f"工作线程启动: {worker_name}")
        
        while self._running:
            try:
                # 获取任务
                task_id, task = await asyncio.wait_for(
                    self._task_queue.get(), timeout=1.0
                )
                
                self.logger.debug(f"工作线程 {worker_name} 开始执行任务: {task_id}")
                
                # 执行任务
                await self._execute_task(task_id, task)
                
                # 标记任务完成
                self._task_queue.task_done()
                
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                self.logger.error(f"工作线程 {worker_name} 发生错误: {e}")
        
        self.logger.debug(f"工作线程停止: {worker_name}")
    
    async def _execute_task(self, task_id: str, task: Task) -> None:
        """执行单个任务"""
        try:
            # 开始任务
            task.start()
            
            # 执行任务函数
            if asyncio.iscoroutinefunction(task.function):
                result = await asyncio.wait_for(
                    task.function(*task.args, **task.kwargs),
                    timeout=task.timeout
                )
            else:
                # 在线程池中执行同步函数
                loop = asyncio.get_event_loop()
                result = await loop.run_in_executor(
                    None, 
                    lambda: task.function(*task.args, **task.kwargs)
                )
            
            # 完成任务
            task.complete(result)
            self.logger.info(f"任务执行成功: {task_id}")
            
        except asyncio.TimeoutError:
            task.fail("任务执行超时")
            self.logger.warning(f"任务执行超时: {task_id}")
        except Exception as e:
            task.fail(str(e))
            self.logger.error(f"任务执行失败: {task_id}, 错误: {e}")


class TaskScheduler:
    """任务调度器"""
    
    def __init__(self, config_manager: ConfigManager):
        """
        初始化任务调度器
        
        Args:
            config_manager: 配置管理器实例
        """
        self.config_manager = config_manager
        self.logger = Logger.get_logger(__name__)
        
        # 任务存储
        self._tasks: Dict[str, Task] = {}
        self._scheduled_tasks: Dict[str, Task] = {}
        
        # 调度器状态
        self._running = False
        self._start_time = None
        
        # 任务执行器
        self.executor = TaskExecutor()
        
        # 调度循环任务
        self._scheduler_task: Optional[asyncio.Task] = None
    
    async def start(self) -> bool:
        """启动任务调度器"""
        try:
            if self._running:
                return True
            
            self.logger.info("启动任务调度器...")
            
            # 启动任务执行器
            await self.executor.start()
            
            # 启动调度循环
            self._scheduler_task = asyncio.create_task(self._scheduler_loop())
            
            self._running = True
            self._start_time = datetime.now()
            self.logger.info("任务调度器启动成功")
            return True
            
        except Exception as e:
            self.logger.error(f"启动任务调度器时发生错误: {e}")
            return False
    
    async def stop(self) -> bool:
        """停止任务调度器"""
        try:
            if not self._running:
                return True
            
            self.logger.info("停止任务调度器...")
            
            # 停止调度循环
            if self._scheduler_task:
                self._scheduler_task.cancel()
                try:
                    await self._scheduler_task
                except asyncio.CancelledError:
                    pass
            
            # 停止任务执行器
            await self.executor.stop()
            
            self._running = False
            self.logger.info("任务调度器已停止")
            return True
            
        except Exception as e:
            self.logger.error(f"停止任务调度器时发生错误: {e}")
            return False
    
    def register_task(self, name: str, function: Callable, **kwargs) -> bool:
        """
        注册任务
        
        Args:
            name: 任务名称
            function: 任务函数
            **kwargs: 任务参数
            
        Returns:
            bool: 注册是否成功
        """
        try:
            if name in self._tasks:
                self.logger.warning(f"任务 {name} 已经注册")
                return False
            
            task = Task(name=name, function=function, **kwargs)
            self._tasks[name] = task
            
            self.logger.info(f"任务注册成功: {name}")
            return True
            
        except Exception as e:
            self.logger.error(f"注册任务 {name} 时发生错误: {e}")
            return False
    
    def execute_task(self, task_name: str, **kwargs) -> Any:
        """
        执行指定任务
        
        Args:
            task_name: 任务名称
            **kwargs: 任务参数
            
        Returns:
            Any: 任务执行结果
        """
        if task_name not in self._tasks:
            raise ValueError(f"任务 {task_name} 未注册")
        
        task = self._tasks[task_name]
        
        # 创建任务实例
        execution_task = Task(
            name=task.name,
            function=task.function,
            args=task.args,
            kwargs={**task.kwargs, **kwargs},
            priority=task.priority,
            timeout=task.timeout,
            max_retries=task.max_retries
        )
        
        # 提交到执行器
        asyncio.create_task(self.executor.submit_task(execution_task))
        
        return execution_task
    
    def schedule_task(self, task_name: str, schedule: str, **kwargs) -> bool:
        """
        调度定时任务
        
        Args:
            task_name: 任务名称
            schedule: 调度表达式 (cron格式)
            **kwargs: 任务参数
            
        Returns:
            bool: 调度是否成功
        """
        try:
            if task_name not in self._tasks:
                self.logger.error(f"任务 {task_name} 未注册")
                return False
            
            # 解析调度表达式 (简化版，实际可以使用croniter库)
            scheduled_time = self._parse_schedule(schedule)
            if not scheduled_time:
                self.logger.error(f"无效的调度表达式: {schedule}")
                return False
            
            task = self._tasks[task_name]
            scheduled_task = Task(
                name=f"{task_name}_scheduled",
                function=task.function,
                args=task.args,
                kwargs={**task.kwargs, **kwargs},
                priority=task.priority,
                timeout=task.timeout,
                max_retries=task.max_retries,
                scheduled_at=scheduled_time
            )
            
            schedule_id = f"{task_name}_{int(scheduled_time.timestamp())}"
            self._scheduled_tasks[schedule_id] = scheduled_task
            
            self.logger.info(f"任务 {task_name} 已调度: {schedule}")
            return True
            
        except Exception as e:
            self.logger.error(f"调度任务 {task_name} 时发生错误: {e}")
            return False
    
    def list_tasks(self) -> List[Dict[str, Any]]:
        """列出所有可用任务"""
        return [task.get_info() for task in self._tasks.values()]
    
    def list_scheduled_tasks(self) -> List[Dict[str, Any]]:
        """列出所有已调度的任务"""
        return [task.get_info() for task in self._scheduled_tasks.values()]
    
    def get_uptime(self) -> float:
        """获取运行时长（秒）"""
        if self._start_time:
            return (datetime.now() - self._start_time).total_seconds()
        return 0.0
    
    async def _scheduler_loop(self) -> None:
        """调度循环"""
        self.logger.debug("调度循环启动")
        
        while self._running:
            try:
                now = datetime.now()
                
                # 检查需要执行的调度任务
                tasks_to_execute = []
                for schedule_id, task in list(self._scheduled_tasks.items()):
                    if task.scheduled_at and now >= task.scheduled_at:
                        tasks_to_execute.append((schedule_id, task))
                
                # 执行到期的任务
                for schedule_id, task in tasks_to_execute:
                    try:
                        await self.executor.submit_task(task)
                        del self._scheduled_tasks[schedule_id]
                        self.logger.info(f"调度任务已执行: {schedule_id}")
                    except Exception as e:
                        self.logger.error(f"执行调度任务 {schedule_id} 时发生错误: {e}")
                
                # 等待一段时间
                await asyncio.sleep(1)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error(f"调度循环发生错误: {e}")
                await asyncio.sleep(5)
        
        self.logger.debug("调度循环停止")

    # 兼容接口：为上层提供显式的异步方法名
    async def start_async(self) -> bool:
        return await self.start()

    async def stop_async(self) -> bool:
        return await self.stop()

    # 提供与 Agent 期望一致的同步/异步包装接口
    def start_sync(self) -> bool:
        """同步方式启动（供外层包装调用）"""
        try:
            asyncio.run(self.start())
            return True
        except RuntimeError:
            # 已在事件循环内时使用创建任务的方式
            loop = asyncio.get_event_loop()
            loop.create_task(self.start())
            return True
        except Exception:
            return False

    def stop_sync(self) -> bool:
        """同步方式停止（供外层包装调用）"""
        try:
            asyncio.run(self.stop())
            return True
        except RuntimeError:
            loop = asyncio.get_event_loop()
            loop.create_task(self.stop())
            return True
        except Exception:
            return False
    
    def _parse_schedule(self, schedule: str) -> Optional[datetime]:
        """
        解析调度表达式 (简化版)
        
        Args:
            schedule: 调度表达式
            
        Returns:
            Optional[datetime]: 下次执行时间
        """
        try:
            # 这里可以实现更复杂的cron表达式解析
            # 目前只支持简单的延迟格式，如 "5m", "1h", "1d"
            if schedule.endswith('m'):
                minutes = int(schedule[:-1])
                return datetime.now() + timedelta(minutes=minutes)
            elif schedule.endswith('h'):
                hours = int(schedule[:-1])
                return datetime.now() + timedelta(hours=hours)
            elif schedule.endswith('d'):
                days = int(schedule[:-1])
                return datetime.now() + timedelta(days=days)
            else:
                # 尝试解析为秒数
                seconds = int(schedule)
                return datetime.now() + timedelta(seconds=seconds)
        except (ValueError, TypeError):
            return None
