"""
错误处理和重试机制 - 提供统一的错误处理和重试逻辑
"""

import asyncio
import functools
import time
from typing import Any, Callable, Dict, List, Optional, Type, Union
from enum import Enum

from .logger import Logger


class ErrorType(Enum):
    """错误类型枚举"""
    NETWORK = "network"
    TIMEOUT = "timeout"
    PERMISSION = "permission"
    CONFIGURATION = "configuration"
    PLUGIN = "plugin"
    TASK = "task"
    SYSTEM = "system"
    UNKNOWN = "unknown"


class RetryStrategy(Enum):
    """重试策略枚举"""
    IMMEDIATE = "immediate"      # 立即重试
    LINEAR_BACKOFF = "linear"    # 线性退避
    EXPONENTIAL_BACKOFF = "exp"  # 指数退避
    FIBONACCI_BACKOFF = "fib"    # 斐波那契退避


class RetryConfig:
    """重试配置类"""
    
    def __init__(
        self,
        max_retries: int = 3,
        base_delay: float = 1.0,
        max_delay: float = 60.0,
        strategy: RetryStrategy = RetryStrategy.EXPONENTIAL_BACKOFF,
        retry_on_exceptions: Optional[List[Type[Exception]]] = None,
        retry_on_result: Optional[Callable[[Any], bool]] = None
    ):
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.strategy = strategy
        self.retry_on_exceptions = retry_on_exceptions or [Exception]
        self.retry_on_result = retry_on_result
    
    def calculate_delay(self, attempt: int) -> float:
        """计算重试延迟时间"""
        if attempt <= 0:
            return 0.0
        
        if self.strategy == RetryStrategy.IMMEDIATE:
            return 0.0
        elif self.strategy == RetryStrategy.LINEAR_BACKOFF:
            delay = self.base_delay * attempt
        elif self.strategy == RetryStrategy.EXPONENTIAL_BACKOFF:
            delay = self.base_delay * (2 ** (attempt - 1))
        elif self.strategy == RetryStrategy.FIBONACCI_BACKOFF:
            delay = self.base_delay * self._fibonacci(attempt)
        else:
            delay = self.base_delay
        
        return min(delay, self.max_delay)
    
    def _fibonacci(self, n: int) -> int:
        """计算斐波那契数"""
        if n <= 1:
            return n
        a, b = 0, 1
        for _ in range(2, n + 1):
            a, b = b, a + b
        return b


class ErrorHandler:
    """错误处理器"""
    
    def __init__(self):
        self.logger = Logger.get_logger(__name__)
        self.error_counts: Dict[str, int] = {}
        self.error_history: List[Dict[str, Any]] = []
    
    def handle_error(
        self,
        error: Exception,
        context: str = "",
        error_type: ErrorType = ErrorType.UNKNOWN,
        **kwargs
    ) -> Dict[str, Any]:
        """
        处理错误并返回错误信息
        
        Args:
            error: 异常对象
            context: 错误上下文
            error_type: 错误类型
            **kwargs: 额外参数
            
        Returns:
            Dict[str, Any]: 错误信息字典
        """
        error_info = {
            "error_type": error_type.value,
            "error_message": str(error),
            "error_class": error.__class__.__name__,
            "context": context,
            "timestamp": time.time(),
            "kwargs": kwargs
        }
        
        # 记录错误
        self._record_error(error_info)
        
        # 根据错误类型处理
        if error_type == ErrorType.NETWORK:
            return self._handle_network_error(error_info)
        elif error_type == ErrorType.TIMEOUT:
            return self._handle_timeout_error(error_info)
        elif error_type == ErrorType.PERMISSION:
            return self._handle_permission_error(error_info)
        elif error_type == ErrorType.CONFIGURATION:
            return self._handle_configuration_error(error_info)
        elif error_type == ErrorType.PLUGIN:
            return self._handle_plugin_error(error_info)
        elif error_type == ErrorType.TASK:
            return self._handle_task_error(error_info)
        elif error_type == ErrorType.SYSTEM:
            return self._handle_system_error(error_info)
        else:
            return self._handle_unknown_error(error_info)
    
    def _record_error(self, error_info: Dict[str, Any]):
        """记录错误信息"""
        error_key = f"{error_info['error_type']}:{error_info['context']}"
        self.error_counts[error_key] = self.error_counts.get(error_key, 0) + 1
        
        # 保持错误历史记录（最多100条）
        self.error_history.append(error_info)
        if len(self.error_history) > 100:
            self.error_history.pop(0)
        
        self.logger.error(
            f"错误 [{error_info['error_type']}] {error_info['context']}: "
            f"{error_info['error_message']}"
        )
    
    def _handle_network_error(self, error_info: Dict[str, Any]) -> Dict[str, Any]:
        """处理网络错误"""
        return {
            **error_info,
            "suggestions": [
                "检查网络连接",
                "验证服务器地址",
                "检查防火墙设置",
                "稍后重试"
            ],
            "retryable": True
        }
    
    def _handle_timeout_error(self, error_info: Dict[str, Any]) -> Dict[str, Any]:
        """处理超时错误"""
        return {
            **error_info,
            "suggestions": [
                "增加超时时间",
                "检查系统负载",
                "优化任务执行",
                "稍后重试"
            ],
            "retryable": True
        }
    
    def _handle_permission_error(self, error_info: Dict[str, Any]) -> Dict[str, Any]:
        """处理权限错误"""
        return {
            **error_info,
            "suggestions": [
                "检查文件权限",
                "以管理员身份运行",
                "修改文件权限",
                "检查用户权限"
            ],
            "retryable": False
        }
    
    def _handle_configuration_error(self, error_info: Dict[str, Any]) -> Dict[str, Any]:
        """处理配置错误"""
        return {
            **error_info,
            "suggestions": [
                "检查配置文件格式",
                "验证配置参数",
                "使用默认配置",
                "重新生成配置"
            ],
            "retryable": False
        }
    
    def _handle_plugin_error(self, error_info: Dict[str, Any]) -> Dict[str, Any]:
        """处理插件错误"""
        return {
            **error_info,
            "suggestions": [
                "检查插件依赖",
                "更新插件版本",
                "禁用问题插件",
                "查看插件日志"
            ],
            "retryable": True
        }
    
    def _handle_task_error(self, error_info: Dict[str, Any]) -> Dict[str, Any]:
        """处理任务错误"""
        return {
            **error_info,
            "suggestions": [
                "检查任务参数",
                "验证任务依赖",
                "查看任务日志",
                "稍后重试"
            ],
            "retryable": True
        }
    
    def _handle_system_error(self, error_info: Dict[str, Any]) -> Dict[str, Any]:
        """处理系统错误"""
        return {
            **error_info,
            "suggestions": [
                "检查系统资源",
                "重启服务",
                "查看系统日志",
                "联系系统管理员"
            ],
            "retryable": True
        }
    
    def _handle_unknown_error(self, error_info: Dict[str, Any]) -> Dict[str, Any]:
        """处理未知错误"""
        return {
            **error_info,
            "suggestions": [
                "查看详细日志",
                "检查错误上下文",
                "报告问题",
                "稍后重试"
            ],
            "retryable": True
        }
    
    def get_error_stats(self) -> Dict[str, Any]:
        """获取错误统计信息"""
        return {
            "total_errors": len(self.error_history),
            "error_counts": self.error_counts,
            "recent_errors": self.error_history[-10:] if self.error_history else []
        }
    
    def clear_error_history(self):
        """清除错误历史"""
        self.error_counts.clear()
        self.error_history.clear()
        self.logger.info("错误历史已清除")


def retry(
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    strategy: RetryStrategy = RetryStrategy.EXPONENTIAL_BACKOFF,
    retry_on_exceptions: Optional[List[Type[Exception]]] = None,
    retry_on_result: Optional[Callable[[Any], bool]] = None
):
    """
    重试装饰器
    
    Args:
        max_retries: 最大重试次数
        base_delay: 基础延迟时间
        max_delay: 最大延迟时间
        strategy: 重试策略
        retry_on_exceptions: 需要重试的异常类型
        retry_on_result: 需要重试的结果判断函数
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            config = RetryConfig(
                max_retries=max_retries,
                base_delay=base_delay,
                max_delay=max_delay,
                strategy=strategy,
                retry_on_exceptions=retry_on_exceptions,
                retry_on_result=retry_on_result
            )
            
            last_exception = None
            
            for attempt in range(max_retries + 1):
                try:
                    result = func(*args, **kwargs)
                    
                    # 检查结果是否需要重试
                    if config.retry_on_result and config.retry_on_result(result):
                        if attempt < max_retries:
                            delay = config.calculate_delay(attempt + 1)
                            time.sleep(delay)
                            continue
                    
                    return result
                    
                except tuple(config.retry_on_exceptions) as e:
                    last_exception = e
                    
                    if attempt < max_retries:
                        delay = config.calculate_delay(attempt + 1)
                        time.sleep(delay)
                    else:
                        break
            
            # 所有重试都失败了
            if last_exception:
                raise last_exception
            
        return wrapper
    
    return decorator


def async_retry(
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    strategy: RetryStrategy = RetryStrategy.EXPONENTIAL_BACKOFF,
    retry_on_exceptions: Optional[List[Type[Exception]]] = None,
    retry_on_result: Optional[Callable[[Any], bool]] = None
):
    """
    异步重试装饰器
    
    Args:
        max_retries: 最大重试次数
        base_delay: 基础延迟时间
        max_delay: 最大延迟时间
        strategy: 重试策略
        retry_on_exceptions: 需要重试的异常类型
        retry_on_result: 需要重试的结果判断函数
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            config = RetryConfig(
                max_retries=max_retries,
                base_delay=base_delay,
                max_delay=max_delay,
                strategy=strategy,
                retry_on_exceptions=retry_on_exceptions,
                retry_on_result=retry_on_result
            )
            
            last_exception = None
            
            for attempt in range(max_retries + 1):
                try:
                    result = await func(*args, **kwargs)
                    
                    # 检查结果是否需要重试
                    if config.retry_on_result and config.retry_on_result(result):
                        if attempt < max_retries:
                            delay = config.calculate_delay(attempt + 1)
                            await asyncio.sleep(delay)
                            continue
                    
                    return result
                    
                except tuple(config.retry_on_exceptions) as e:
                    last_exception = e
                    
                    if attempt < max_retries:
                        delay = config.calculate_delay(attempt + 1)
                        await asyncio.sleep(delay)
                    else:
                        break
            
            # 所有重试都失败了
            if last_exception:
                raise last_exception
            
        return wrapper
    
    return decorator


# 全局错误处理器实例
error_handler = ErrorHandler()
