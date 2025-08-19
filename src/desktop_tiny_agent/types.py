"""
类型定义 - Desktop Tiny Agent 的类型注解和数据结构定义
"""

from typing import Any, Dict, List, Optional, Union, Callable, Protocol
from pathlib import Path
from enum import Enum
from datetime import datetime


# 基础类型别名
ConfigValue = Union[str, int, float, bool, List[Any], Dict[str, Any], None]
ConfigDict = Dict[str, ConfigValue]
PathLike = Union[str, Path]


class TaskStatus(Enum):
    """任务状态枚举"""
    PENDING = "pending"      # 等待执行
    RUNNING = "running"      # 正在执行
    COMPLETED = "completed"  # 执行完成
    FAILED = "failed"        # 执行失败
    CANCELLED = "cancelled"  # 已取消
    TIMEOUT = "timeout"      # 执行超时


class PluginStatus(Enum):
    """插件状态枚举"""
    UNLOADED = "unloaded"    # 未加载
    LOADING = "loading"      # 加载中
    LOADED = "loaded"        # 已加载
    ENABLED = "enabled"      # 已启用
    DISABLED = "disabled"    # 已禁用
    ERROR = "error"          # 错误状态


class LogLevel(Enum):
    """日志级别枚举"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


# 任务相关类型
class TaskInfo(Protocol):
    """任务信息协议"""
    name: str
    description: str
    parameters: Dict[str, Any]
    timeout: Optional[float]
    retry_count: int
    dependencies: List[str]


class TaskResult(Protocol):
    """任务结果协议"""
    success: bool
    data: Any
    error: Optional[str]
    execution_time: float
    timestamp: datetime


class TaskExecution(Protocol):
    """任务执行协议"""
    task_id: str
    task_name: str
    status: TaskStatus
    start_time: datetime
    end_time: Optional[datetime]
    result: Optional[TaskResult]
    error: Optional[str]


# 插件相关类型
class PluginInfo(Protocol):
    """插件信息协议"""
    name: str
    version: str
    description: str
    author: str
    dependencies: List[str]
    status: PluginStatus
    tasks: List[TaskInfo]


class PluginConfig(Protocol):
    """插件配置协议"""
    enabled: bool
    config: ConfigDict
    auto_load: bool
    priority: int


# 配置相关类型
class AgentConfig(Protocol):
    """代理配置协议"""
    name: str
    version: str
    log_level: LogLevel
    plugins_dir: PathLike
    tasks: Dict[str, Any]
    plugins: Dict[str, PluginConfig]


# 事件相关类型
class EventType(Enum):
    """事件类型枚举"""
    PLUGIN_LOADED = "plugin_loaded"
    PLUGIN_UNLOADED = "plugin_unloaded"
    TASK_STARTED = "task_started"
    TASK_COMPLETED = "task_completed"
    TASK_FAILED = "task_failed"
    CONFIG_CHANGED = "config_changed"
    AGENT_STARTED = "agent_started"
    AGENT_STOPPED = "agent_stopped"


class Event(Protocol):
    """事件协议"""
    event_type: EventType
    timestamp: datetime
    data: Dict[str, Any]
    source: str


# 监控相关类型
class SystemMetrics(Protocol):
    """系统指标协议"""
    cpu_percent: float
    memory_percent: float
    disk_usage: Dict[str, float]
    network_io: Dict[str, int]
    timestamp: datetime


class PerformanceMetrics(Protocol):
    """性能指标协议"""
    task_execution_time: Dict[str, float]
    plugin_response_time: Dict[str, float]
    memory_usage: float
    cpu_usage: float
    timestamp: datetime


# 网络相关类型
class NetworkConfig(Protocol):
    """网络配置协议"""
    host: str
    port: int
    ssl_enabled: bool
    ssl_cert: Optional[PathLike]
    ssl_key: Optional[PathLike]
    timeout: float


class APIResponse(Protocol):
    """API响应协议"""
    success: bool
    data: Any
    error: Optional[str]
    message: str
    timestamp: datetime


# 文件相关类型
class FileInfo(Protocol):
    """文件信息协议"""
    path: Path
    name: str
    size: int
    modified_time: datetime
    is_file: bool
    is_dir: bool
    permissions: str


class FileOperation(Protocol):
    """文件操作协议"""
    operation: str
    source: PathLike
    destination: Optional[PathLike]
    success: bool
    error: Optional[str]
    timestamp: datetime


# 调度相关类型
class ScheduleConfig(Protocol):
    """调度配置协议"""
    cron_expression: str
    timezone: str
    enabled: bool
    max_instances: int
    timeout: float


class ScheduledTask(Protocol):
    """调度任务协议"""
    task_name: str
    schedule: ScheduleConfig
    next_run: datetime
    last_run: Optional[datetime]
    run_count: int
    enabled: bool


# 安全相关类型
class SecurityConfig(Protocol):
    """安全配置协议"""
    authentication_enabled: bool
    authorization_enabled: bool
    ssl_enabled: bool
    allowed_origins: List[str]
    api_keys: List[str]


class User(Protocol):
    """用户协议"""
    username: str
    email: str
    permissions: List[str]
    is_active: bool
    last_login: Optional[datetime]


# 数据库相关类型
class DatabaseConfig(Protocol):
    """数据库配置协议"""
    type: str  # sqlite, postgresql, mysql
    host: Optional[str]
    port: Optional[int]
    database: str
    username: Optional[str]
    password: Optional[str]
    ssl_mode: Optional[str]


class DatabaseConnection(Protocol):
    """数据库连接协议"""
    is_connected: bool
    connection_string: str
    last_activity: datetime


# 缓存相关类型
class CacheConfig(Protocol):
    """缓存配置协议"""
    type: str  # memory, redis, memcached
    host: Optional[str]
    port: Optional[int]
    max_size: int
    ttl: int


class CacheEntry(Protocol):
    """缓存条目协议"""
    key: str
    value: Any
    created_at: datetime
    expires_at: datetime
    access_count: int


# 通知相关类型
class NotificationType(Enum):
    """通知类型枚举"""
    INFO = "info"
    SUCCESS = "success"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class Notification(Protocol):
    """通知协议"""
    type: NotificationType
    title: str
    message: str
    timestamp: datetime
    read: bool
    actions: List[str]


# 统计相关类型
class Statistics(Protocol):
    """统计信息协议"""
    total_tasks: int
    successful_tasks: int
    failed_tasks: int
    total_plugins: int
    active_plugins: int
    uptime: float
    last_reset: datetime


# 健康检查相关类型
class HealthStatus(Enum):
    """健康状态枚举"""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


class HealthCheck(Protocol):
    """健康检查协议"""
    component: str
    status: HealthStatus
    message: str
    timestamp: datetime
    details: Dict[str, Any]


# 版本相关类型
class Version(Protocol):
    """版本协议"""
    major: int
    minor: int
    patch: int
    pre_release: Optional[str]
    build: Optional[str]


class Dependency(Protocol):
    """依赖协议"""
    name: str
    version: str
    required: bool
    installed: bool
    compatible: bool


# 国际化相关类型
class Locale(Protocol):
    """本地化协议"""
    language: str
    country: str
    encoding: str
    date_format: str
    time_format: str


class Translation(Protocol):
    """翻译协议"""
    key: str
    locale: str
    value: str
    context: Optional[str]


# 工具函数类型
class ValidationResult(Protocol):
    """验证结果协议"""
    is_valid: bool
    errors: List[str]
    warnings: List[str]


class ConversionResult(Protocol):
    """转换结果协议"""
    success: bool
    result: Any
    error: Optional[str]


# 回调函数类型
TaskCallback = Callable[[str, TaskResult], None]
PluginCallback = Callable[[str, PluginInfo], None]
EventCallback = Callable[[Event], None]
ErrorCallback = Callable[[Exception, str], None]
ProgressCallback = Callable[[int, int, str], None]


# 泛型容器类型
TaskList = List[TaskInfo]
PluginList = List[PluginInfo]
EventList = List[Event]
ErrorList = List[Exception]
ConfigList = List[ConfigDict]


# 联合类型
AnyConfig = Union[AgentConfig, PluginConfig, TaskInfo, ConfigDict]
AnyResult = Union[TaskResult, PluginInfo, ConfigDict, Any]
AnyCallback = Union[TaskCallback, PluginCallback, EventCallback, ErrorCallback, ProgressCallback]


# 类型检查工具
def is_valid_config(config: Any) -> bool:
    """检查配置是否有效"""
    return isinstance(config, dict) and "name" in config


def is_valid_task(task: Any) -> bool:
    """检查任务是否有效"""
    return isinstance(task, dict) and "name" in task and "execute" in task


def is_valid_plugin(plugin: Any) -> bool:
    """检查插件是否有效"""
    return hasattr(plugin, 'name') and hasattr(plugin, 'execute')


# 类型转换工具
def to_path(path: PathLike) -> Path:
    """转换为Path对象"""
    return Path(path) if isinstance(path, str) else path


def to_dict(obj: Any) -> Dict[str, Any]:
    """转换为字典"""
    if isinstance(obj, dict):
        return obj
    elif hasattr(obj, '__dict__'):
        return obj.__dict__
    else:
        return {"value": obj}


def from_dict(data: Dict[str, Any], target_class: type) -> Any:
    """从字典创建对象"""
    if hasattr(target_class, 'from_dict'):
        return target_class.from_dict(data)
    else:
        return target_class(**data)
