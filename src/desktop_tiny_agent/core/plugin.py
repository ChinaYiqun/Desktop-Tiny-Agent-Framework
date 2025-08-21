"""
插件系统 - 支持动态加载和管理的插件架构
"""

import importlib
import inspect
import os
import sys
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List, Optional, Type, Union
import yaml

from .config import ConfigManager
from ..utils.logger import Logger


class Plugin(ABC):
    """
    插件基类 - 所有插件必须继承此类
    """
    
    # 插件元数据
    name: str = "unknown_plugin"
    version: str = "1.0.0"
    description: str = "插件描述"
    author: str = "未知作者"
    dependencies: List[str] = []
    
    def __init__(self):
        """初始化插件"""
        self.logger = Logger.get_logger(f"plugin.{self.name}")
        self.config = None
        self._initialized = False
    
    @abstractmethod
    def on_load(self) -> bool:
        """
        插件加载时调用
        
        Returns:
            bool: 加载是否成功
        """
        pass
    
    @abstractmethod
    def on_unload(self) -> bool:
        """
        插件卸载时调用
        
        Returns:
            bool: 卸载是否成功
        """
        pass
    
    def on_enable(self) -> bool:
        """
        插件启用时调用
        
        Returns:
            bool: 启用是否成功
        """
        return True
    
    def on_disable(self) -> bool:
        """
        插件禁用时调用
        
        Returns:
            bool: 禁用是否成功
        """
        return True
    
    def execute(self, task_name: str, **kwargs) -> Any:
        """
        执行插件任务
        
        Args:
            task_name: 任务名称
            **kwargs: 任务参数
            
        Returns:
            Any: 任务执行结果
        """
        self.logger.warning(f"插件 {self.name} 未实现 execute 方法")
        return None
    
    def get_tasks(self) -> List[Dict[str, Any]]:
        """
        获取插件提供的任务列表
        
        Returns:
            List[Dict[str, Any]]: 任务信息列表
        """
        return []
    
    def get_config_schema(self) -> Dict[str, Any]:
        """
        获取插件配置模式
        
        Returns:
            Dict[str, Any]: 配置模式字典
        """
        return {}
    
    def set_config(self, config: Dict[str, Any]) -> None:
        """
        设置插件配置
        
        Args:
            config: 配置字典
        """
        self.config = config
    
    def get_info(self) -> Dict[str, Any]:
        """
        获取插件信息
        
        Returns:
            Dict[str, Any]: 插件信息字典
        """
        return {
            "name": self.name,
            "version": self.version,
            "description": self.description,
            "author": self.author,
            "dependencies": self.dependencies,
            "initialized": self._initialized,
            "tasks": self.get_tasks()
        }


class PluginManager:
    """
    插件管理器 - 负责插件的加载、管理和生命周期控制
    """
    
    def __init__(self, config_manager: ConfigManager):
        """
        初始化插件管理器
        
        Args:
            config_manager: 配置管理器实例
        """
        self.config_manager = config_manager
        self.logger = Logger.get_logger(__name__)
        
        # 插件存储
        self._plugins: Dict[str, Plugin] = {}
        self._plugin_classes: Dict[str, Type[Plugin]] = {}
        self._plugin_paths: Dict[str, Path] = {}
        
        # 插件状态
        self._running = False
        
        # 插件搜索路径
        self.plugin_directories = [
            Path.home() / ".desktop-tiny-agent" / "plugins",
            Path.cwd() / "plugins",
            Path(__file__).parent.parent.parent / "plugins"
        ]
    
    def load_plugin(self, plugin_name: str) -> bool:
        """
        加载指定插件
        
        Args:
            plugin_name: 插件名称或路径
            
        Returns:
            bool: 加载是否成功
        """
        try:
            # 检查插件是否已经加载
            if plugin_name in self._plugins:
                self.logger.warning(f"插件 {plugin_name} 已经加载")
                return True
            
            plugin_class: Optional[Type[Plugin]] = None
            plugin_path = Path(plugin_name)
            
            # 1) 如果传入的是文件路径，优先从文件加载
            if plugin_path.exists() and plugin_path.is_file():
                plugin_class = self._load_plugin_from_file(plugin_path)
                if plugin_class:
                    # 记录路径，键使用插件声明名或文件名
                    declared_name = getattr(plugin_class, 'name', plugin_path.stem)
                    self._plugin_paths[declared_name] = plugin_path
                    plugin_name = declared_name
            
            # 2) 否则尝试从不同位置加载插件
            if plugin_class is None:
                plugin_class = self._find_plugin_class(plugin_name)
            if not plugin_class:
                self.logger.error(f"找不到插件: {plugin_name}")
                return False
            
            # 创建插件实例
            plugin_instance = plugin_class()
            
            # 加载插件配置
            self._load_plugin_config(plugin_instance)
            
            # 调用插件加载方法
            if not plugin_instance.on_load():
                self.logger.error(f"插件 {plugin_name} 加载失败")
                return False
            
            # 注册插件
            self._plugins[plugin_name] = plugin_instance
            self._plugin_classes[plugin_name] = plugin_class
            
            self.logger.info(f"插件 {plugin_name} 加载成功")
            return True
            
        except Exception as e:
            self.logger.error(f"加载插件 {plugin_name} 时发生错误: {e}")
            return False
    
    def load_plugins_from_directory(self, directory: Union[str, Path]) -> List[str]:
        """
        从指定目录加载所有插件
        
        Args:
            directory: 插件目录路径
            
        Returns:
            List[str]: 成功加载的插件名称列表
        """
        directory = Path(directory)
        if not directory.exists():
            self.logger.warning(f"插件目录不存在: {directory}")
            return []
        
        loaded_plugins = []
        
        # 查找插件文件
        for plugin_file in directory.glob("*.py"):
            if plugin_file.name.startswith("_"):
                continue
            
            try:
                # 直接使用路径加载，确保任意目录下的插件可被加载
                if self.load_plugin(str(plugin_file)):
                    # 取已注册键名
                    registered_name = None
                    for name, path in self._plugin_paths.items():
                        if path == plugin_file:
                            registered_name = name
                            break
                    loaded_plugins.append(registered_name or plugin_file.stem)
            except Exception as e:
                self.logger.error(f"加载插件文件 {plugin_file} 时发生错误: {e}")
        
        return loaded_plugins

    def get_loaded_plugins(self) -> List[Plugin]:
        """返回已加载的插件实例列表"""
        return list(self._plugins.values())

    def execute_task_across_plugins(self, task_name: str, **kwargs) -> Any:
        """
        在所有已加载插件中尝试执行任务，返回首个非 None 的结果；若均无结果则返回 None
        """
        for plugin in self._plugins.values():
            try:
                result = plugin.execute(task_name, **kwargs)
                if result is not None:
                    return result
            except Exception as e:
                self.logger.error(f"插件 {plugin.name} 执行任务 {task_name} 出错: {e}")
        return None
    
    def unload_plugin(self, plugin_name: str) -> bool:
        """
        卸载指定插件
        
        Args:
            plugin_name: 插件名称
            
        Returns:
            bool: 卸载是否成功
        """
        try:
            if plugin_name not in self._plugins:
                self.logger.warning(f"插件 {plugin_name} 未加载")
                return True
            
            plugin = self._plugins[plugin_name]
            
            # 调用插件卸载方法
            if not plugin.on_unload():
                self.logger.error(f"插件 {plugin_name} 卸载失败")
                return False
            
            # 从注册表中移除
            del self._plugins[plugin_name]
            del self._plugin_classes[plugin_name]
            
            if plugin_name in self._plugin_paths:
                del self._plugin_paths[plugin_name]
            
            self.logger.info(f"插件 {plugin_name} 卸载成功")
            return True
            
        except Exception as e:
            self.logger.error(f"卸载插件 {plugin_name} 时发生错误: {e}")
            return False
    
    def get_plugin(self, plugin_name: str) -> Optional[Plugin]:
        """
        获取插件实例
        
        Args:
            plugin_name: 插件名称
            
        Returns:
            Optional[Plugin]: 插件实例，如果不存在则返回None
        """
        return self._plugins.get(plugin_name)
    
    def get_plugin_info(self, plugin_name: str) -> Optional[Dict[str, Any]]:
        """
        获取插件信息
        
        Args:
            plugin_name: 插件名称
            
        Returns:
            Optional[Dict[str, Any]]: 插件信息字典
        """
        plugin = self.get_plugin(plugin_name)
        if plugin:
            return plugin.get_info()
        return None
    
    def list_plugins(self) -> List[Dict[str, Any]]:
        """
        列出所有已加载的插件
        
        Returns:
            List[Dict[str, Any]]: 插件信息列表
        """
        return [plugin.get_info() for plugin in self._plugins.values()]
    
    def execute_plugin_task(self, plugin_name: str, task_name: str, **kwargs) -> Any:
        """
        执行插件的指定任务
        
        Args:
            plugin_name: 插件名称
            task_name: 任务名称
            **kwargs: 任务参数
            
        Returns:
            Any: 任务执行结果
        """
        plugin = self.get_plugin(plugin_name)
        if not plugin:
            raise ValueError(f"插件 {plugin_name} 未加载")
        
        return plugin.execute(task_name, **kwargs)
    
    def start(self) -> bool:
        """
        启动插件管理器
        
        Returns:
            bool: 启动是否成功
        """
        try:
            if self._running:
                return True
            
            self.logger.info("启动插件管理器...")
            
            # 启用所有插件
            for plugin_name, plugin in self._plugins.items():
                try:
                    if not plugin.on_enable():
                        self.logger.warning(f"插件 {plugin_name} 启用失败")
                except Exception as e:
                    self.logger.error(f"启用插件 {plugin_name} 时发生错误: {e}")
            
            self._running = True
            self.logger.info("插件管理器启动成功")
            return True
            
        except Exception as e:
            self.logger.error(f"启动插件管理器时发生错误: {e}")
            return False
    
    async def start_async(self) -> bool:
        """异步启动插件管理器（与测试用例接口一致）"""
        return self.start()
    
    def stop(self) -> bool:
        """
        停止插件管理器
        
        Returns:
            bool: 停止是否成功
        """
        try:
            if not self._running:
                return True
            
            self.logger.info("停止插件管理器...")
            
            # 禁用所有插件
            for plugin_name, plugin in self._plugins.items():
                try:
                    if not plugin.on_disable():
                        self.logger.warning(f"插件 {plugin_name} 禁用失败")
                except Exception as e:
                    self.logger.error(f"禁用插件 {plugin_name} 时发生错误: {e}")
            
            self._running = False
            self.logger.info("插件管理器已停止")
            return True
            
        except Exception as e:
            self.logger.error(f"停止插件管理器时发生错误: {e}")
            return False
    
    async def stop_async(self) -> bool:
        """异步停止插件管理器（与测试用例接口一致）"""
        return self.stop()
    
    def _find_plugin_class(self, plugin_name: str) -> Optional[Type[Plugin]]:
        """
        查找插件类
        
        Args:
            plugin_name: 插件名称
            
        Returns:
            Optional[Type[Plugin]]: 插件类，如果找不到则返回None
        """
        # 尝试从已注册的类中查找
        if plugin_name in self._plugin_classes:
            return self._plugin_classes[plugin_name]
        
        # 尝试从插件目录中查找
        for plugin_dir in self.plugin_directories:
            plugin_file = plugin_dir / f"{plugin_name}.py"
            if plugin_file.exists():
                return self._load_plugin_from_file(plugin_file)
        
        # 尝试从Python模块中导入
        try:
            module = importlib.import_module(plugin_name)
            for name, obj in inspect.getmembers(module):
                if (inspect.isclass(obj) and 
                    issubclass(obj, Plugin) and 
                    obj != Plugin):
                    return obj
        except ImportError:
            pass
        
        return None
    
    def _load_plugin_from_file(self, plugin_file: Path) -> Optional[Type[Plugin]]:
        """
        从文件加载插件类
        
        Args:
            plugin_file: 插件文件路径
            
        Returns:
            Optional[Type[Plugin]]: 插件类，如果加载失败则返回None
        """
        try:
            # 将插件目录添加到Python路径
            plugin_dir = plugin_file.parent
            if str(plugin_dir) not in sys.path:
                sys.path.insert(0, str(plugin_dir))
            
            # 导入模块
            module_name = plugin_file.stem
            module = importlib.import_module(module_name)
            
            # 查找插件类
            for name, obj in inspect.getmembers(module):
                if (inspect.isclass(obj) and 
                    issubclass(obj, Plugin) and 
                    obj != Plugin):
                    return obj
            
            return None
            
        except Exception as e:
            self.logger.error(f"从文件加载插件时发生错误: {e}")
            return None
    
    def _load_plugin_config(self, plugin: Plugin) -> None:
        """
        加载插件配置
        
        Args:
            plugin: 插件实例
        """
        try:
            config_key = f"plugins.{plugin.name}"
            config = self.config_manager.get(config_key, {})
            plugin.set_config(config)
        except Exception as e:
            self.logger.warning(f"加载插件 {plugin.name} 配置时发生错误: {e}")
