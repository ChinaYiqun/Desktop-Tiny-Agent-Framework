"""
Desktop Tiny Agent - 轻量级桌面智能代理框架

一个模块化、可扩展的桌面自动化框架，支持插件化架构。
"""

__version__ = "0.1.0"
__author__ = "Desktop Tiny Agent Team"
__email__ = "team@desktop-tiny-agent.com"

from .core.agent import Agent
from .core.plugin import Plugin, PluginManager
from .core.task import Task, TaskScheduler
from .core.config import AgentConfig, ConfigManager
from .utils.logger import Logger
from .utils.error_handler import ErrorHandler, error_handler, retry, async_retry, ErrorType, RetryStrategy
from .utils.config_validator import ConfigValidator, ConfigSanitizer, config_validator, config_sanitizer
from .types import *

# 为向后兼容保留别名
Config = AgentConfig

__all__ = [
    "Agent",
    "Plugin", 
    "PluginManager",
    "Task",
    "TaskScheduler", 
    "Config",
    "ConfigManager",
    "Logger",
    "ErrorHandler",
    "error_handler",
    "retry",
    "async_retry",
    "ErrorType",
    "RetryStrategy",
    "ConfigValidator",
    "ConfigSanitizer",
    "config_validator",
    "config_sanitizer",
]
