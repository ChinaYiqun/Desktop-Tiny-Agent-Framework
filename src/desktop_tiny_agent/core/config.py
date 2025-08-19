"""
配置管理系统 - 支持多种配置格式和配置验证
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import yaml
from pydantic import BaseModel, Field, ValidationError

from ..utils.logger import Logger


class AgentConfig(BaseModel):
    """代理配置模型"""
    
    # 基本配置
    name: str = Field(default="Desktop Tiny Agent", description="代理名称")
    version: str = Field(default="0.1.0", description="代理版本")
    
    # 日志配置
    logging: Dict[str, Any] = Field(default_factory=lambda: {
        "level": "INFO",
        "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        "file": None,
        "max_size": "10MB",
        "backup_count": 5
    })
    
    # 插件配置
    plugins: Dict[str, Any] = Field(default_factory=dict)
    
    # 任务配置
    tasks: Dict[str, Any] = Field(default_factory=lambda: {
        "max_workers": 4,
        "default_timeout": 300,
        "max_retries": 3
    })
    
    # 系统配置
    system: Dict[str, Any] = Field(default_factory=lambda: {
        "auto_start": False,
        "check_updates": True,
        "plugin_auto_reload": False
    })
    
    # 安全配置
    security: Dict[str, Any] = Field(default_factory=lambda: {
        "allowed_plugins": [],
        "blocked_plugins": [],
        "require_authentication": False
    })


class ConfigManager:
    """
    配置管理器 - 负责配置的加载、验证和管理
    """
    
    def __init__(self, config_path: Optional[Union[str, Path]] = None):
        """
        初始化配置管理器
        
        Args:
            config_path: 配置文件路径，如果为None则使用默认配置
        """
        self.logger = Logger.get_logger(__name__)
        
        # 配置存储
        self._config: Dict[str, Any] = {}
        self._config_path: Optional[Path] = None
        self._default_config: Dict[str, Any] = {}
        
        # 初始化默认配置
        self._init_default_config()
        
        # 加载配置文件
        if config_path:
            self.load_config(config_path)
        else:
            self._load_default_config()
    
    def _init_default_config(self) -> None:
        """初始化默认配置"""
        default_config = AgentConfig()
        self._default_config = default_config.dict()
        
        # 设置默认配置
        self._config = self._default_config.copy()
    
    def _load_default_config(self) -> None:
        """加载默认配置"""
        self._config = self._default_config.copy()
        self.logger.info("已加载默认配置")
    
    def load_config(self, config_path: Union[str, Path]) -> bool:
        """
        加载配置文件
        
        Args:
            config_path: 配置文件路径
            
        Returns:
            bool: 加载是否成功
        """
        try:
            config_path = Path(config_path)
            
            if not config_path.exists():
                self.logger.warning(f"配置文件不存在: {config_path}")
                return False
            
            # 根据文件扩展名选择加载方法
            if config_path.suffix.lower() in ['.yaml', '.yml']:
                config_data = self._load_yaml_config(config_path)
            elif config_path.suffix.lower() == '.json':
                config_data = self._load_json_config(config_path)
            else:
                self.logger.error(f"不支持的配置文件格式: {config_path.suffix}")
                return False
            
            if config_data is None:
                return False
            
            # 验证配置
            if not self._validate_config(config_data):
                return False
            
            # 合并配置
            self._merge_config(config_data)
            
            self._config_path = config_path
            self.logger.info(f"配置文件加载成功: {config_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"加载配置文件时发生错误: {e}")
            return False
    
    def _load_yaml_config(self, config_path: Path) -> Optional[Dict[str, Any]]:
        """加载YAML配置文件"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config_data = yaml.safe_load(f)
            return config_data
        except Exception as e:
            self.logger.error(f"加载YAML配置文件时发生错误: {e}")
            return None
    
    def _load_json_config(self, config_path: Path) -> Optional[Dict[str, Any]]:
        """加载JSON配置文件"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config_data = json.load(f)
            return config_data
        except Exception as e:
            self.logger.error(f"加载JSON配置文件时发生错误: {e}")
            return None
    
    def _validate_config(self, config_data: Dict[str, Any]) -> bool:
        """
        验证配置数据
        
        Args:
            config_data: 配置数据
            
        Returns:
            bool: 验证是否通过
        """
        try:
            # 使用Pydantic模型验证配置
            validated_config = AgentConfig(**config_data)
            return True
        except ValidationError as e:
            self.logger.error(f"配置验证失败: {e}")
            return False
        except Exception as e:
            self.logger.error(f"配置验证时发生错误: {e}")
            return False
    
    def _merge_config(self, new_config: Dict[str, Any]) -> None:
        """
        合并配置
        
        Args:
            new_config: 新配置数据
        """
        def deep_merge(base: Dict[str, Any], update: Dict[str, Any]) -> Dict[str, Any]:
            """深度合并字典"""
            result = base.copy()
            for key, value in update.items():
                if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                    result[key] = deep_merge(result[key], value)
                else:
                    result[key] = value
            return result
        
        self._config = deep_merge(self._default_config, new_config)
    
    def save_config(self, config_path: Optional[Union[str, Path]] = None) -> bool:
        """
        保存配置到文件
        
        Args:
            config_path: 配置文件路径，如果为None则使用当前配置路径
            
        Returns:
            bool: 保存是否成功
        """
        try:
            if config_path is None:
                config_path = self._config_path
            
            if config_path is None:
                self.logger.error("未指定配置文件路径")
                return False
            
            config_path = Path(config_path)
            
            # 确保目录存在
            config_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 根据文件扩展名选择保存方法
            if config_path.suffix.lower() in ['.yaml', '.yml']:
                success = self._save_yaml_config(config_path)
            elif config_path.suffix.lower() == '.json':
                success = self._save_json_config(config_path)
            else:
                self.logger.error(f"不支持的配置文件格式: {config_path.suffix}")
                return False
            
            if success:
                self._config_path = config_path
                self.logger.info(f"配置已保存到: {config_path}")
            
            return success
            
        except Exception as e:
            self.logger.error(f"保存配置文件时发生错误: {e}")
            return False
    
    def _save_yaml_config(self, config_path: Path) -> bool:
        """保存YAML配置文件"""
        try:
            with open(config_path, 'w', encoding='utf-8') as f:
                yaml.dump(self._config, f, default_flow_style=False, allow_unicode=True)
            return True
        except Exception as e:
            self.logger.error(f"保存YAML配置文件时发生错误: {e}")
            return False
    
    def _save_json_config(self, config_path: Path) -> bool:
        """保存JSON配置文件"""
        try:
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(self._config, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            self.logger.error(f"保存JSON配置文件时发生错误: {e}")
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置值
        
        Args:
            key: 配置键，支持点号分隔的嵌套键
            default: 默认值
            
        Returns:
            Any: 配置值
        """
        try:
            keys = key.split('.')
            value = self._config
            
            for k in keys:
                if isinstance(value, dict) and k in value:
                    value = value[k]
                else:
                    return default
            
            return value
        except Exception:
            return default
    
    def set(self, key: str, value: Any) -> bool:
        """
        设置配置值
        
        Args:
            key: 配置键，支持点号分隔的嵌套键
            value: 配置值
            
        Returns:
            bool: 设置是否成功
        """
        try:
            keys = key.split('.')
            config = self._config
            
            # 导航到父级配置
            for k in keys[:-1]:
                if k not in config:
                    config[k] = {}
                config = config[k]
            
            # 设置值
            config[keys[-1]] = value
            
            self.logger.debug(f"配置已设置: {key} = {value}")
            return True
            
        except Exception as e:
            self.logger.error(f"设置配置 {key} 时发生错误: {e}")
            return False
    
    def has(self, key: str) -> bool:
        """
        检查配置键是否存在
        
        Args:
            key: 配置键
            
        Returns:
            bool: 键是否存在
        """
        return self.get(key) is not None
    
    def get_all(self) -> Dict[str, Any]:
        """
        获取所有配置
        
        Returns:
            Dict[str, Any]: 所有配置
        """
        return self._config.copy()
    
    def reset(self) -> None:
        """重置为默认配置"""
        self._config = self._default_config.copy()
        self.logger.info("配置已重置为默认值")
    
    def reload(self) -> bool:
        """
        重新加载配置文件
        
        Returns:
            bool: 重新加载是否成功
        """
        if self._config_path:
            return self.load_config(self._config_path)
        return False
    
    def is_loaded(self) -> bool:
        """
        检查配置是否已加载
        
        Returns:
            bool: 配置是否已加载
        """
        return len(self._config) > 0
    
    def get_config_path(self) -> Optional[Path]:
        """
        获取当前配置文件路径
        
        Returns:
            Optional[Path]: 配置文件路径
        """
        return self._config_path
    
    def create_default_config(self, config_path: Union[str, Path]) -> bool:
        """
        创建默认配置文件
        
        Args:
            config_path: 配置文件路径
            
        Returns:
            bool: 创建是否成功
        """
        try:
            config_path = Path(config_path)
            
            # 确保目录存在
            config_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 创建默认配置
            default_config = AgentConfig()
            
            # 根据文件扩展名选择保存方法
            if config_path.suffix.lower() in ['.yaml', '.yml']:
                with open(config_path, 'w', encoding='utf-8') as f:
                    yaml.dump(default_config.dict(), f, default_flow_style=False, allow_unicode=True)
            elif config_path.suffix.lower() == '.json':
                with open(config_path, 'w', encoding='utf-8') as f:
                    json.dump(default_config.dict(), f, indent=2, ensure_ascii=False)
            else:
                self.logger.error(f"不支持的配置文件格式: {config_path.suffix}")
                return False
            
            self.logger.info(f"默认配置文件已创建: {config_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"创建默认配置文件时发生错误: {e}")
            return False
