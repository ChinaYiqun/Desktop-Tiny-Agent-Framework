"""
核心代理类 - Desktop Tiny Agent 的主要入口点
"""

import asyncio
import logging
from typing import Any, Dict, List, Optional, Union
from pathlib import Path
import time

from .plugin import PluginManager
from .task import TaskScheduler
from .config import ConfigManager
from ..utils.logger import Logger


class Agent:
    """
    桌面智能代理的核心类
    
    负责协调插件、任务调度和配置管理。
    """
    
    def __init__(self, config_path: Optional[Union[str, Path]] = None):
        """
        初始化代理实例
        
        Args:
            config_path: 配置文件路径，如果为None则使用默认配置
        """
        self.logger = Logger.get_logger(__name__)
        self.logger.info("初始化 Desktop Tiny Agent...")
        
        # 初始化核心组件
        self.config_manager = ConfigManager(config_path)
        self.plugin_manager = PluginManager(self.config_manager)
        self.task_scheduler = TaskScheduler(self.config_manager)
        
        # 代理状态
        self._running = False
        self._plugins_loaded = False
        self._start_time = None
        
        self.logger.info("Desktop Tiny Agent 初始化完成")
    
    def load_plugin(self, plugin_name: str) -> bool:
        """
        加载指定插件
        
        Args:
            plugin_name: 插件名称或路径
            
        Returns:
            bool: 加载是否成功
        """
        try:
            success = self.plugin_manager.load_plugin(plugin_name)
            if success:
                self.logger.info(f"插件 {plugin_name} 加载成功")
                self._plugins_loaded = True
            else:
                self.logger.warning(f"插件 {plugin_name} 加载失败")
            return success
        except Exception as e:
            self.logger.error(f"加载插件 {plugin_name} 时发生错误: {e}")
            return False
    
    async def load_plugin_async(self, plugin_name: str) -> bool:
        """
        异步加载指定插件
        
        Args:
            plugin_name: 插件名称或路径
            
        Returns:
            bool: 加载是否成功
        """
        try:
            # 在线程池中执行同步操作
            loop = asyncio.get_event_loop()
            success = await loop.run_in_executor(None, self.load_plugin, plugin_name)
            return success
        except Exception as e:
            self.logger.error(f"异步加载插件 {plugin_name} 时发生错误: {e}")
            return False
    
    def load_plugins_from_directory(self, directory: Union[str, Path]) -> List[str]:
        """
        从指定目录加载所有插件
        
        Args:
            directory: 插件目录路径
            
        Returns:
            List[str]: 成功加载的插件名称列表
        """
        try:
            loaded_plugins = self.plugin_manager.load_plugins_from_directory(directory)
            if loaded_plugins:
                self._plugins_loaded = True
            self.logger.info(f"从目录 {directory} 加载了 {len(loaded_plugins)} 个插件")
            return loaded_plugins
        except Exception as e:
            self.logger.error(f"从目录加载插件时发生错误: {e}")
            return []
    
    async def load_plugins_from_directory_async(self, directory: Union[str, Path]) -> List[str]:
        """
        异步从指定目录加载所有插件
        
        Args:
            directory: 插件目录路径
            
        Returns:
            List[str]: 成功加载的插件名称列表
        """
        try:
            loop = asyncio.get_event_loop()
            loaded_plugins = await loop.run_in_executor(
                None, self.load_plugins_from_directory, directory
            )
            return loaded_plugins
        except Exception as e:
            self.logger.error(f"异步从目录加载插件时发生错误: {e}")
            return []
    
    def execute_task(self, task_name: str, **kwargs) -> Any:
        """
        执行指定任务
        
        Args:
            task_name: 任务名称
            **kwargs: 任务参数
            
        Returns:
            Any: 任务执行结果
        """
        try:
            self.logger.info(f"执行任务: {task_name}")
            # 优先通过任务调度器执行
            try:
                result = self.task_scheduler.execute_task(task_name, **kwargs)
                self.logger.info(f"任务 {task_name} 通过调度器执行完成")
                return result
            except ValueError:
                # 仅当未注册任务等值错误时，回退到插件执行
                self.logger.debug(f"任务 {task_name} 未在调度器注册，回退到插件执行")
                result = self.plugin_manager.execute_task_across_plugins(task_name, **kwargs)
                self.logger.info(f"任务 {task_name} 插件执行完成")
                return result
        except Exception as e:
            self.logger.error(f"执行任务 {task_name} 时发生错误: {e}")
            raise
    
    async def execute_task_async(self, task_name: str, **kwargs) -> Any:
        """
        异步执行指定任务
        
        Args:
            task_name: 任务名称
            **kwargs: 任务参数
            
        Returns:
            Any: 任务执行结果
        """
        try:
            self.logger.info(f"异步执行任务: {task_name}")
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None, self.execute_task, task_name, **kwargs
            )
            self.logger.info(f"异步任务 {task_name} 执行完成")
            return result
        except Exception as e:
            self.logger.error(f"异步执行任务 {task_name} 时发生错误: {e}")
            raise
    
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
            success = self.task_scheduler.schedule_task(task_name, schedule, **kwargs)
            if success:
                self.logger.info(f"任务 {task_name} 已调度: {schedule}")
            return success
        except Exception as e:
            self.logger.error(f"调度任务 {task_name} 时发生错误: {e}")
            return False
    
    async def schedule_task_async(self, task_name: str, schedule: str, **kwargs) -> bool:
        """
        异步调度定时任务
        
        Args:
            task_name: 任务名称
            schedule: 调度表达式 (cron格式)
            **kwargs: 任务参数
            
        Returns:
            bool: 调度是否成功
        """
        try:
            loop = asyncio.get_event_loop()
            success = await loop.run_in_executor(
                None, self.schedule_task, task_name, schedule, **kwargs
            )
            return success
        except Exception as e:
            self.logger.error(f"异步调度任务 {task_name} 时发生错误: {e}")
            return False
    
    def get_plugin_info(self, plugin_name: str) -> Optional[Dict[str, Any]]:
        """
        获取插件信息
        
        Args:
            plugin_name: 插件名称
            
        Returns:
            Optional[Dict[str, Any]]: 插件信息字典
        """
        return self.plugin_manager.get_plugin_info(plugin_name)
    
    def list_plugins(self) -> List[Dict[str, Any]]:
        """
        列出所有已加载的插件
        
        Returns:
            List[Dict[str, Any]]: 插件信息列表
        """
        return self.plugin_manager.list_plugins()
    
    def list_tasks(self) -> List[Dict[str, Any]]:
        """
        列出所有可用任务
        
        Returns:
            List[Dict[str, Any]]: 任务信息列表
        """
        return self.task_scheduler.list_tasks()
    
    def start(self) -> bool:
        """
        启动代理
        
        Returns:
            bool: 启动是否成功
        """
        try:
            if self._running:
                self.logger.warning("代理已经在运行中")
                return True
            
            self.logger.info("启动 Desktop Tiny Agent...")
            
            # 启动任务调度器（直接调用，测试环境为同步Mock）
            self.task_scheduler.start()
            
            # 启动插件管理器
            self.plugin_manager.start()
            
            self._running = True
            self._start_time = time.time()
            self.logger.info("Desktop Tiny Agent 启动成功")
            return True
            
        except Exception as e:
            self.logger.error(f"启动代理时发生错误: {e}")
            return False
    
    async def start_async(self) -> bool:
        """
        异步启动代理
        
        Returns:
            bool: 启动是否成功
        """
        try:
            if self._running:
                self.logger.warning("代理已经在运行中")
                return True
            
            self.logger.info("异步启动 Desktop Tiny Agent...")
            
            # 异步启动任务调度器
            await self.task_scheduler.start_async()
            
            # 异步启动插件管理器
            await self.plugin_manager.start_async()
            
            self._running = True
            self._start_time = time.time()
            self.logger.info("Desktop Tiny Agent 异步启动成功")
            return True
            
        except Exception as e:
            self.logger.error(f"异步启动代理时发生错误: {e}")
            return False
    
    def stop(self) -> bool:
        """
        停止代理
        
        Returns:
            bool: 停止是否成功
        """
        try:
            if not self._running:
                self.logger.warning("代理未在运行")
                return True
            
            self.logger.info("停止 Desktop Tiny Agent...")
            
            # 停止任务调度器
            self.task_scheduler.stop()
            
            # 停止插件管理器
            self.plugin_manager.stop()
            
            self._running = False
            self._start_time = None
            self.logger.info("Desktop Tiny Agent 已停止")
            return True
            
        except Exception as e:
            self.logger.error(f"停止代理时发生错误: {e}")
            return False
    
    async def stop_async(self) -> bool:
        """
        异步停止代理
        
        Returns:
            bool: 停止是否成功
        """
        try:
            if not self._running:
                self.logger.warning("代理未在运行")
                return True
            
            self.logger.info("异步停止 Desktop Tiny Agent...")
            
            # 异步停止任务调度器
            await self.task_scheduler.stop_async()
            
            # 异步停止插件管理器
            await self.plugin_manager.stop_async()
            
            self._running = False
            self._start_time = None
            self.logger.info("Desktop Tiny Agent 异步停止成功")
            return True
            
        except Exception as e:
            self.logger.error(f"异步停止代理时发生错误: {e}")
            return False
    
    def is_running(self) -> bool:
        """
        检查代理是否正在运行
        
        Returns:
            bool: 运行状态
        """
        return self._running
    
    def get_status(self) -> Dict[str, Any]:
        """
        获取代理状态信息
        
        Returns:
            Dict[str, Any]: 状态信息字典
        """
        uptime = 0
        if self._running and self._start_time:
            uptime = time.time() - self._start_time
        
        return {
            "running": self._running,
            "plugins_loaded": len(self.list_plugins()),
            "tasks_available": len(self.list_tasks()),
            "config_loaded": self.config_manager.is_loaded(),
            "uptime": uptime,
            "start_time": self._start_time
        }
    
    def get_uptime(self) -> float:
        """
        获取代理运行时间（秒）
        
        Returns:
            float: 运行时间
        """
        if self._running and self._start_time:
            return time.time() - self._start_time
        return 0.0
    
    def reload_config(self) -> bool:
        """
        重新加载配置
        
        Returns:
            bool: 重载是否成功
        """
        try:
            self.logger.info("重新加载配置...")
            success = self.config_manager.reload_config()
            if success:
                self.logger.info("配置重载成功")
            else:
                self.logger.warning("配置重载失败")
            return success
        except Exception as e:
            self.logger.error(f"重载配置时发生错误: {e}")
            return False
    
    def reload_plugins(self) -> bool:
        """
        重新加载所有插件
        
        Returns:
            bool: 重载是否成功
        """
        try:
            self.logger.info("重新加载插件...")
            # 停止所有插件
            self.plugin_manager.stop()
            
            # 重新加载插件
            success = self.plugin_manager.reload_plugins()
            
            # 重新启动插件管理器
            if success:
                self.plugin_manager.start()
                self.logger.info("插件重载成功")
            else:
                self.logger.warning("插件重载失败")
            
            return success
        except Exception as e:
            self.logger.error(f"重载插件时发生错误: {e}")
            return False
    
    def __enter__(self):
        """上下文管理器入口"""
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.stop()
    
    async def __aenter__(self):
        """异步上下文管理器入口"""
        await self.start_async()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口"""
        await self.stop_async()
    
    def __del__(self):
        """析构函数"""
        if self._running:
            self.stop()
