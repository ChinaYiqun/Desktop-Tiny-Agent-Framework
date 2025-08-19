"""
日志系统 - 支持多种日志格式和输出方式
"""

import logging
import logging.handlers
import os
import sys
from pathlib import Path
from typing import Optional, Union


class Logger:
    """
    日志管理器 - 提供统一的日志接口
    """
    
    _loggers: dict = {}
    _default_level = logging.INFO
    _default_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    @classmethod
    def get_logger(cls, name: str, level: Optional[int] = None) -> logging.Logger:
        """
        获取日志记录器
        
        Args:
            name: 日志记录器名称
            level: 日志级别，如果为None则使用默认级别
            
        Returns:
            logging.Logger: 日志记录器实例
        """
        if name in cls._loggers:
            return cls._loggers[name]
        
        # 创建新的日志记录器
        logger = logging.getLogger(name)
        
        # 设置日志级别
        if level is None:
            level = cls._default_level
        logger.setLevel(level)
        
        # 避免重复添加处理器
        if not logger.handlers:
            cls._setup_logger(logger, name)
        
        cls._loggers[name] = logger
        return logger
    
    @classmethod
    def _setup_logger(cls, logger: logging.Logger, name: str) -> None:
        """
        设置日志记录器
        
        Args:
            logger: 日志记录器实例
            name: 日志记录器名称
        """
        # 创建控制台处理器
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        
        # 创建格式化器
        formatter = logging.Formatter(cls._default_format)
        console_handler.setFormatter(formatter)
        
        # 添加处理器
        logger.addHandler(console_handler)
        
        # 为特定模块添加文件处理器
        if name.startswith('desktop_tiny_agent'):
            cls._add_file_handler(logger, name)
    
    @classmethod
    def _add_file_handler(cls, logger: logging.Logger, name: str) -> None:
        """
        添加文件处理器
        
        Args:
            logger: 日志记录器实例
            name: 日志记录器名称
        """
        try:
            # 创建日志目录
            log_dir = Path.home() / ".desktop-tiny-agent" / "logs"
            log_dir.mkdir(parents=True, exist_ok=True)
            
            # 创建日志文件路径
            log_file = log_dir / f"{name.replace('.', '_')}.log"
            
            # 创建轮转文件处理器
            file_handler = logging.handlers.RotatingFileHandler(
                log_file,
                maxBytes=10 * 1024 * 1024,  # 10MB
                backupCount=5,
                encoding='utf-8'
            )
            file_handler.setLevel(logging.DEBUG)
            
            # 创建格式化器
            formatter = logging.Formatter(cls._default_format)
            file_handler.setFormatter(formatter)
            
            # 添加处理器
            logger.addHandler(file_handler)
            
        except Exception as e:
            # 如果无法创建文件处理器，则忽略错误
            pass
    
    @classmethod
    def set_default_level(cls, level: int) -> None:
        """
        设置默认日志级别
        
        Args:
            level: 日志级别
        """
        cls._default_level = level
        
        # 更新所有现有日志记录器的级别
        for logger in cls._loggers.values():
            logger.setLevel(level)
    
    @classmethod
    def set_default_format(cls, format_string: str) -> None:
        """
        设置默认日志格式
        
        Args:
            format_string: 日志格式字符串
        """
        cls._default_format = format_string
        
        # 更新所有现有日志记录器的格式
        for logger in cls._loggers.values():
            for handler in logger.handlers:
                if isinstance(handler.formatter, logging.Formatter):
                    handler.formatter = logging.Formatter(format_string)
    
    @classmethod
    def configure_logging(cls, config: dict) -> None:
        """
        根据配置配置日志系统
        
        Args:
            config: 日志配置字典
        """
        try:
            # 设置日志级别
            level_name = config.get('level', 'INFO')
            level = getattr(logging, level_name.upper(), logging.INFO)
            cls.set_default_level(level)
            
            # 设置日志格式
            format_string = config.get('format', cls._default_format)
            cls.set_default_format(format_string)
            
            # 设置文件日志
            log_file = config.get('file')
            if log_file:
                cls._setup_file_logging(log_file, config)
            
        except Exception as e:
            print(f"配置日志系统时发生错误: {e}")
    
    @classmethod
    def _setup_file_logging(cls, log_file: str, config: dict) -> None:
        """
        设置文件日志
        
        Args:
            log_file: 日志文件路径
            config: 日志配置
        """
        try:
            log_path = Path(log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 获取配置参数
            max_size = config.get('max_size', '10MB')
            backup_count = config.get('backup_count', 5)
            
            # 解析文件大小
            if isinstance(max_size, str):
                if max_size.endswith('MB'):
                    max_bytes = int(max_size[:-2]) * 1024 * 1024
                elif max_size.endswith('KB'):
                    max_bytes = int(max_size[:-2]) * 1024
                else:
                    max_bytes = int(max_size)
            else:
                max_bytes = max_size
            
            # 为根日志记录器添加文件处理器
            root_logger = logging.getLogger()
            
            # 移除现有的文件处理器
            for handler in root_logger.handlers[:]:
                if isinstance(handler, logging.handlers.RotatingFileHandler):
                    root_logger.removeHandler(handler)
            
            # 添加新的文件处理器
            file_handler = logging.handlers.RotatingFileHandler(
                log_path,
                maxBytes=max_bytes,
                backupCount=backup_count,
                encoding='utf-8'
            )
            file_handler.setLevel(logging.DEBUG)
            
            formatter = logging.Formatter(cls._default_format)
            file_handler.setFormatter(formatter)
            
            root_logger.addHandler(file_handler)
            
        except Exception as e:
            print(f"设置文件日志时发生错误: {e}")
    
    @classmethod
    def get_log_level(cls, level_name: str) -> int:
        """
        获取日志级别
        
        Args:
            level_name: 日志级别名称
            
        Returns:
            int: 日志级别值
        """
        level_map = {
            'DEBUG': logging.DEBUG,
            'INFO': logging.INFO,
            'WARNING': logging.WARNING,
            'ERROR': logging.ERROR,
            'CRITICAL': logging.CRITICAL
        }
        return level_map.get(level_name.upper(), logging.INFO)
    
    @classmethod
    def cleanup(cls) -> None:
        """清理日志资源"""
        for logger in cls._loggers.values():
            for handler in logger.handlers[:]:
                handler.close()
                logger.removeHandler(handler)
        cls._loggers.clear()


# 便捷函数
def get_logger(name: str, level: Optional[int] = None) -> logging.Logger:
    """
    获取日志记录器的便捷函数
    
    Args:
        name: 日志记录器名称
        level: 日志级别
        
    Returns:
        logging.Logger: 日志记录器实例
    """
    return Logger.get_logger(name, level)


def set_log_level(level: Union[str, int]) -> None:
    """
    设置日志级别的便捷函数
    
    Args:
        level: 日志级别（字符串或整数）
    """
    if isinstance(level, str):
        level = Logger.get_log_level(level)
    Logger.set_default_level(level)


def configure_logging(config: dict) -> None:
    """
    配置日志系统的便捷函数
    
    Args:
        config: 日志配置字典
    """
    Logger.configure_logging(config)
