"""
系统监控插件 - 监控系统资源使用情况
"""

import psutil
import time
from typing import Any, Dict, List
from pathlib import Path

from desktop_tiny_agent import Plugin


class SystemMonitorPlugin(Plugin):
    """系统监控插件"""
    
    name = "system_monitor"
    version = "1.0.0"
    description = "监控系统资源使用情况，包括CPU、内存、磁盘和网络"
    author = "Desktop Tiny Agent Team"
    dependencies = []
    
    def __init__(self):
        super().__init__()
        self._monitoring = False
        self._monitor_interval = 5  # 监控间隔（秒）
    
    def on_load(self) -> bool:
        """插件加载时调用"""
        try:
            self.logger.info("系统监控插件加载成功")
            self._initialized = True
            return True
        except Exception as e:
            self.logger.error(f"系统监控插件加载失败: {e}")
            return False
    
    def on_unload(self) -> bool:
        """插件卸载时调用"""
        try:
            if self._monitoring:
                self.stop_monitoring()
            self.logger.info("系统监控插件卸载成功")
            return True
        except Exception as e:
            self.logger.error(f"系统监控插件卸载失败: {e}")
            return False
    
    def execute(self, task_name: str, **kwargs) -> Any:
        """
        执行插件任务
        
        Args:
            task_name: 任务名称
            **kwargs: 任务参数
            
        Returns:
            Any: 任务执行结果
        """
        if task_name == "get_system_info":
            return self.get_system_info()
        elif task_name == "get_cpu_info":
            return self.get_cpu_info()
        elif task_name == "get_memory_info":
            return self.get_memory_info()
        elif task_name == "get_disk_info":
            return self.get_disk_info()
        elif task_name == "get_network_info":
            return self.get_network_info()
        elif task_name == "start_monitoring":
            return self.start_monitoring(**kwargs)
        elif task_name == "stop_monitoring":
            return self.stop_monitoring()
        elif task_name == "get_processes":
            return self.get_processes(**kwargs)
        else:
            self.logger.warning(f"未知任务: {task_name}")
            return None
    
    def get_tasks(self) -> List[Dict[str, Any]]:
        """获取插件提供的任务列表"""
        return [
            {
                "name": "get_system_info",
                "description": "获取系统基本信息",
                "parameters": {}
            },
            {
                "name": "get_cpu_info",
                "description": "获取CPU使用情况",
                "parameters": {}
            },
            {
                "name": "get_memory_info",
                "description": "获取内存使用情况",
                "parameters": {}
            },
            {
                "name": "get_disk_info",
                "description": "获取磁盘使用情况",
                "parameters": {}
            },
            {
                "name": "get_network_info",
                "description": "获取网络使用情况",
                "parameters": {}
            },
            {
                "name": "start_monitoring",
                "description": "开始系统监控",
                "parameters": {
                    "interval": "监控间隔（秒）"
                }
            },
            {
                "name": "stop_monitoring",
                "description": "停止系统监控",
                "parameters": {}
            },
            {
                "name": "get_processes",
                "description": "获取进程列表",
                "parameters": {
                    "limit": "返回的进程数量限制"
                }
            }
        ]
    
    def get_system_info(self) -> Dict[str, Any]:
        """获取系统基本信息"""
        try:
            boot_time = psutil.boot_time()
            boot_time_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(boot_time))
            
            return {
                "platform": psutil.sys.platform,
                "system": psutil.sys.platform,
                "python_version": psutil.sys.version,
                "boot_time": boot_time_str,
                "uptime": time.time() - boot_time,
                "cpu_count": psutil.cpu_count(),
                "cpu_count_logical": psutil.cpu_count(logical=True)
            }
        except Exception as e:
            self.logger.error(f"获取系统信息失败: {e}")
            return {"error": str(e)}
    
    def get_cpu_info(self) -> Dict[str, Any]:
        """获取CPU使用情况"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_freq = psutil.cpu_freq()
            cpu_stats = psutil.cpu_stats()
            
            return {
                "usage_percent": cpu_percent,
                "frequency": {
                    "current": cpu_freq.current if cpu_freq else None,
                    "min": cpu_freq.min if cpu_freq else None,
                    "max": cpu_freq.max if cpu_freq else None
                },
                "stats": {
                    "ctx_switches": cpu_stats.ctx_switches,
                    "interrupts": cpu_stats.interrupts,
                    "soft_interrupts": cpu_stats.soft_interrupts,
                    "syscalls": cpu_stats.syscalls
                }
            }
        except Exception as e:
            self.logger.error(f"获取CPU信息失败: {e}")
            return {"error": str(e)}
    
    def get_memory_info(self) -> Dict[str, Any]:
        """获取内存使用情况"""
        try:
            memory = psutil.virtual_memory()
            swap = psutil.swap_memory()
            
            return {
                "virtual": {
                    "total": memory.total,
                    "available": memory.available,
                    "used": memory.used,
                    "free": memory.free,
                    "percent": memory.percent
                },
                "swap": {
                    "total": swap.total,
                    "used": swap.used,
                    "free": swap.free,
                    "percent": swap.percent
                }
            }
        except Exception as e:
            self.logger.error(f"获取内存信息失败: {e}")
            return {"error": str(e)}
    
    def get_disk_info(self) -> Dict[str, Any]:
        """获取磁盘使用情况"""
        try:
            disk_partitions = psutil.disk_partitions()
            disk_usage = {}
            
            for partition in disk_partitions:
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    disk_usage[partition.device] = {
                        "mountpoint": partition.mountpoint,
                        "fstype": partition.fstype,
                        "total": usage.total,
                        "used": usage.used,
                        "free": usage.free,
                        "percent": usage.percent
                    }
                except PermissionError:
                    # 某些分区可能没有权限访问
                    continue
            
            return disk_usage
        except Exception as e:
            self.logger.error(f"获取磁盘信息失败: {e}")
            return {"error": str(e)}
    
    def get_network_info(self) -> Dict[str, Any]:
        """获取网络使用情况"""
        try:
            net_io = psutil.net_io_counters()
            net_if_addrs = psutil.net_if_addrs()
            net_if_stats = psutil.net_if_stats()
            
            return {
                "io_counters": {
                    "bytes_sent": net_io.bytes_sent,
                    "bytes_recv": net_io.bytes_recv,
                    "packets_sent": net_io.packets_sent,
                    "packets_recv": net_io.packets_recv
                },
                "interfaces": {
                    name: {
                        "addresses": [addr.address for addr in addrs],
                        "stats": net_if_stats.get(name, {})
                    }
                    for name, addrs in net_if_addrs.items()
                }
            }
        except Exception as e:
            self.logger.error(f"获取网络信息失败: {e}")
            return {"error": str(e)}
    
    def get_processes(self, limit: int = 10) -> List[Dict[str, Any]]:
        """获取进程列表"""
        try:
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
                try:
                    proc_info = proc.info
                    processes.append({
                        "pid": proc_info['pid'],
                        "name": proc_info['name'],
                        "cpu_percent": proc_info['cpu_percent'],
                        "memory_percent": proc_info['memory_percent']
                    })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            # 按CPU使用率排序
            processes.sort(key=lambda x: x['cpu_percent'] or 0, reverse=True)
            
            return processes[:limit]
        except Exception as e:
            self.logger.error(f"获取进程列表失败: {e}")
            return {"error": str(e)}
    
    def start_monitoring(self, interval: int = 5) -> bool:
        """开始系统监控"""
        try:
            if self._monitoring:
                self.logger.warning("监控已经在运行中")
                return True
            
            self._monitoring = True
            self._monitor_interval = interval
            
            self.logger.info(f"开始系统监控，间隔: {interval}秒")
            
            # 这里可以实现后台监控逻辑
            # 例如启动一个线程定期收集系统信息
            
            return True
        except Exception as e:
            self.logger.error(f"启动监控失败: {e}")
            return False
    
    def stop_monitoring(self) -> bool:
        """停止系统监控"""
        try:
            if not self._monitoring:
                self.logger.warning("监控未在运行")
                return True
            
            self._monitoring = False
            self.logger.info("系统监控已停止")
            return True
        except Exception as e:
            self.logger.error(f"停止监控失败: {e}")
            return False
    
    def get_config_schema(self) -> Dict[str, Any]:
        """获取插件配置模式"""
        return {
            "monitor_interval": {
                "type": "integer",
                "default": 5,
                "description": "监控间隔（秒）",
                "minimum": 1,
                "maximum": 3600
            },
            "log_metrics": {
                "type": "boolean",
                "default": True,
                "description": "是否记录监控指标"
            },
            "alert_thresholds": {
                "type": "object",
                "properties": {
                    "cpu_percent": {
                        "type": "number",
                        "default": 80,
                        "description": "CPU使用率告警阈值"
                    },
                    "memory_percent": {
                        "type": "number",
                        "default": 85,
                        "description": "内存使用率告警阈值"
                    },
                    "disk_percent": {
                        "type": "number",
                        "default": 90,
                        "description": "磁盘使用率告警阈值"
                    }
                }
            }
        }
