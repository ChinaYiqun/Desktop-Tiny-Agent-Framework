"""
配置验证器 - 验证配置文件的格式和内容
"""

import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Union, Tuple
from datetime import datetime

from .logger import Logger


class ConfigValidator:
    """配置验证器"""
    
    def __init__(self):
        self.logger = Logger.get_logger(__name__)
        self.errors: List[str] = []
        self.warnings: List[str] = []
        
        # 定义配置模式
        self.config_schema = {
            "agent": {
                "required": True,
                "type": dict,
                "fields": {
                    "name": {"required": True, "type": str, "min_length": 1, "max_length": 100},
                    "version": {"required": True, "type": str, "pattern": r"^\d+\.\d+\.\d+.*$"},
                    "log_level": {"required": False, "type": str, "allowed_values": ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]},
                    "plugins_dir": {"required": False, "type": str, "path_exists": False},
                    "max_plugins": {"required": False, "type": int, "min_value": 1, "max_value": 1000},
                    "auto_reload": {"required": False, "type": bool}
                }
            },
            "plugins": {
                "required": False,
                "type": dict,
                "fields": {
                    "*": {  # 通配符，表示任意插件名
                        "type": dict,
                        "fields": {
                            "enabled": {"required": False, "type": bool},
                            "config": {"required": False, "type": dict},
                            "auto_load": {"required": False, "type": bool},
                            "priority": {"required": False, "type": int, "min_value": 0, "max_value": 1000},
                            "dependencies": {"required": False, "type": list, "item_type": str}
                        }
                    }
                }
            },
            "tasks": {
                "required": False,
                "type": dict,
                "fields": {
                    "default_timeout": {"required": False, "type": int, "min_value": 1, "max_value": 86400},
                    "max_concurrent": {"required": False, "type": int, "min_value": 1, "max_value": 100},
                    "retry_count": {"required": False, "type": int, "min_value": 0, "max_value": 10},
                    "retry_delay": {"required": False, "type": int, "min_value": 1, "max_value": 3600},
                    "scheduler": {
                        "required": False,
                        "type": dict,
                        "fields": {
                            "enabled": {"required": False, "type": bool},
                            "timezone": {"required": False, "type": str, "pattern": r"^[A-Za-z_]+/[A-Za-z_]+$"},
                            "max_jobs": {"required": False, "type": int, "min_value": 1, "max_value": 1000}
                        }
                    }
                }
            },
            "logging": {
                "required": False,
                "type": dict,
                "fields": {
                    "file": {"required": False, "type": str, "path_exists": False},
                    "max_size": {"required": False, "type": int, "min_value": 1024, "max_value": 1073741824},
                    "backup_count": {"required": False, "type": int, "min_value": 0, "max_value": 100},
                    "format": {"required": False, "type": str},
                    "date_format": {"required": False, "type": str}
                }
            },
            "network": {
                "required": False,
                "type": dict,
                "fields": {
                    "host": {"required": False, "type": str, "pattern": r"^[\w\.-]+$"},
                    "port": {"required": False, "type": int, "min_value": 1, "max_value": 65535},
                    "ssl_enabled": {"required": False, "type": bool},
                    "ssl_cert": {"required": False, "type": str, "path_exists": True},
                    "ssl_key": {"required": False, "type": str, "path_exists": True},
                    "timeout": {"required": False, "type": int, "min_value": 1, "max_value": 3600}
                }
            },
            "security": {
                "required": False,
                "type": dict,
                "fields": {
                    "authentication_enabled": {"required": False, "type": bool},
                    "authorization_enabled": {"required": False, "type": bool},
                    "api_keys": {"required": False, "type": list, "item_type": str},
                    "allowed_origins": {"required": False, "type": list, "item_type": str},
                    "max_connections": {"required": False, "type": int, "min_value": 1, "max_value": 10000}
                }
            },
            "monitoring": {
                "required": False,
                "type": dict,
                "fields": {
                    "enabled": {"required": False, "type": bool},
                    "interval": {"required": False, "type": int, "min_value": 1, "max_value": 3600},
                    "metrics": {"required": False, "type": list, "item_type": str},
                    "export": {"required": False, "type": dict, "fields": {
                        "prometheus": {"required": False, "type": bool},
                        "statsd": {"required": False, "type": bool},
                        "file": {"required": False, "type": str}
                    }}
                }
            }
        }
    
    def validate_config(self, config: Dict[str, Any]) -> Tuple[bool, List[str], List[str]]:
        """
        验证配置
        
        Args:
            config: 配置字典
            
        Returns:
            Tuple[bool, List[str], List[str]]: (是否有效, 错误列表, 警告列表)
        """
        self.errors.clear()
        self.warnings.clear()
        
        if not isinstance(config, dict):
            self.errors.append("配置必须是字典格式")
            return False, self.errors, self.warnings
        
        # 验证顶级配置项
        self._validate_section(config, self.config_schema, "")
        
        # 验证插件特定配置
        if "plugins" in config:
            self._validate_plugin_configs(config["plugins"])
        
        # 验证任务特定配置
        if "tasks" in config:
            self._validate_task_configs(config["tasks"])
        
        # 验证路径配置
        self._validate_paths(config)
        
        # 验证依赖关系
        self._validate_dependencies(config)
        
        return len(self.errors) == 0, self.errors, self.warnings
    
    def _validate_section(self, config: Dict[str, Any], schema: Dict[str, Any], path: str):
        """验证配置节"""
        for field_name, field_schema in schema["fields"].items():
            if field_name == "*":  # 通配符字段
                continue
            
            if field_name in config:
                self._validate_field(config[field_name], field_schema, f"{path}.{field_name}" if path else field_name)
            elif field_schema.get("required", False):
                self.errors.append(f"缺少必需字段: {path}.{field_name}" if path else field_name)
    
    def _validate_field(self, value: Any, schema: Dict[str, Any], path: str):
        """验证字段值"""
        # 类型检查
        expected_type = schema.get("type")
        if expected_type and not isinstance(value, expected_type):
            self.errors.append(f"字段 {path} 类型错误: 期望 {expected_type.__name__}, 实际 {type(value).__name__}")
            return
        
        # 字符串长度检查
        if isinstance(value, str):
            if "min_length" in schema and len(value) < schema["min_length"]:
                self.errors.append(f"字段 {path} 长度过短: 最小 {schema['min_length']} 字符")
            if "max_length" in schema and len(value) > schema["max_length"]:
                self.errors.append(f"字段 {path} 长度过长: 最大 {schema['max_length']} 字符")
            
            # 模式匹配检查
            if "pattern" in schema:
                if not re.match(schema["pattern"], value):
                    self.errors.append(f"字段 {path} 格式错误: 不匹配模式 {schema['pattern']}")
            
            # 允许值检查
            if "allowed_values" in schema and value not in schema["allowed_values"]:
                self.errors.append(f"字段 {path} 值无效: {value}, 允许值: {schema['allowed_values']}")
        
        # 数值范围检查
        if isinstance(value, (int, float)):
            if "min_value" in schema and value < schema["min_value"]:
                self.errors.append(f"字段 {path} 值过小: 最小 {schema['min_value']}")
            if "max_value" in schema and value > schema["max_value"]:
                self.errors.append(f"字段 {path} 值过大: 最大 {schema['max_value']}")
        
        # 列表检查
        if isinstance(value, list):
            if "item_type" in schema:
                for i, item in enumerate(value):
                    if not isinstance(item, schema["item_type"]):
                        self.errors.append(f"字段 {path}[{i}] 类型错误: 期望 {schema['item_type'].__name__}")
        
        # 字典递归检查
        if isinstance(value, dict) and "fields" in schema:
            self._validate_section(value, schema, path)
    
    def _validate_plugin_configs(self, plugins_config: Dict[str, Any]):
        """验证插件配置"""
        for plugin_name, plugin_config in plugins_config.items():
            if not isinstance(plugin_config, dict):
                self.errors.append(f"插件 {plugin_name} 配置必须是字典格式")
                continue
            
            # 检查插件名称格式
            if not re.match(r"^[a-zA-Z_][a-zA-Z0-9_]*$", plugin_name):
                self.warnings.append(f"插件名称 {plugin_name} 格式不规范，建议使用字母、数字和下划线")
            
            # 检查依赖关系
            if "dependencies" in plugin_config:
                deps = plugin_config["dependencies"]
                if not isinstance(deps, list):
                    self.errors.append(f"插件 {plugin_name} 的依赖必须是列表格式")
                else:
                    for dep in deps:
                        if not isinstance(dep, str):
                            self.errors.append(f"插件 {plugin_name} 的依赖项必须是字符串")
                        elif dep not in plugins_config:
                            self.warnings.append(f"插件 {plugin_name} 依赖的插件 {dep} 未在配置中定义")
    
    def _validate_task_configs(self, tasks_config: Dict[str, Any]):
        """验证任务配置"""
        # 检查超时设置
        if "default_timeout" in tasks_config:
            timeout = tasks_config["default_timeout"]
            if timeout > 3600:  # 1小时
                self.warnings.append("默认任务超时时间较长，建议不超过1小时")
        
        # 检查并发设置
        if "max_concurrent" in tasks_config:
            max_concurrent = tasks_config["max_concurrent"]
            if max_concurrent > 50:
                self.warnings.append("最大并发任务数较高，可能影响系统性能")
        
        # 检查调度器配置
        if "scheduler" in tasks_config:
            scheduler_config = tasks_config["scheduler"]
            if isinstance(scheduler_config, dict) and "timezone" in scheduler_config:
                timezone = scheduler_config["timezone"]
                if not self._is_valid_timezone(timezone):
                    self.warnings.append(f"时区设置 {timezone} 可能不是标准时区格式")
    
    def _validate_paths(self, config: Dict[str, Any]):
        """验证路径配置"""
        path_fields = [
            ("agent.plugins_dir", config.get("agent", {}).get("plugins_dir")),
            ("logging.file", config.get("logging", {}).get("file")),
            ("network.ssl_cert", config.get("network", {}).get("ssl_cert")),
            ("network.ssl_key", config.get("network", {}).get("ssl_key")),
            ("monitoring.export.file", config.get("monitoring", {}).get("export", {}).get("file"))
        ]
        
        for field_path, path_value in path_fields:
            if path_value and isinstance(path_value, str):
                if not self._is_valid_path(path_value):
                    self.warnings.append(f"路径 {field_path}: {path_value} 格式可能不正确")
    
    def _validate_dependencies(self, config: Dict[str, Any]):
        """验证配置依赖关系"""
        # 检查网络配置依赖
        network_config = config.get("network", {})
        if network_config.get("ssl_enabled") and not (network_config.get("ssl_cert") and network_config.get("ssl_key")):
            self.errors.append("启用SSL时必须提供SSL证书和密钥文件路径")
        
        # 检查监控配置依赖
        monitoring_config = config.get("monitoring", {})
        if monitoring_config.get("enabled") and not monitoring_config.get("interval"):
            self.warnings.append("启用监控时建议设置监控间隔")
    
    def _is_valid_path(self, path_str: str) -> bool:
        """检查路径格式是否有效"""
        try:
            Path(path_str)
            return True
        except Exception:
            return False
    
    def _is_valid_timezone(self, timezone: str) -> bool:
        """检查时区格式是否有效"""
        # 简单的时区格式检查
        timezone_pattern = r"^[A-Za-z_]+/[A-Za-z_]+$"
        return bool(re.match(timezone_pattern, timezone))
    
    def get_validation_summary(self) -> Dict[str, Any]:
        """获取验证摘要"""
        return {
            "is_valid": len(self.errors) == 0,
            "error_count": len(self.errors),
            "warning_count": len(self.warnings),
            "errors": self.errors,
            "warnings": self.warnings
        }
    
    def print_validation_results(self):
        """打印验证结果"""
        if self.errors:
            self.logger.error("配置验证失败:")
            for error in self.errors:
                self.logger.error(f"  ❌ {error}")
        
        if self.warnings:
            self.logger.warning("配置验证警告:")
            for warning in self.warnings:
                self.logger.warning(f"  ⚠️  {warning}")
        
        if not self.errors and not self.warnings:
            self.logger.info("✅ 配置验证通过")
        elif not self.errors:
            self.logger.info("✅ 配置验证通过（有警告）")
        else:
            self.logger.error("❌ 配置验证失败")


class ConfigSanitizer:
    """配置清理器"""
    
    @staticmethod
    def sanitize_config(config: Dict[str, Any]) -> Dict[str, Any]:
        """
        清理和标准化配置
        
        Args:
            config: 原始配置
            
        Returns:
            Dict[str, Any]: 清理后的配置
        """
        sanitized = config.copy()
        
        # 设置默认值
        sanitized.setdefault("agent", {})
        sanitized["agent"].setdefault("log_level", "INFO")
        sanitized["agent"].setdefault("max_plugins", 100)
        sanitized["agent"].setdefault("auto_reload", False)
        
        sanitized.setdefault("tasks", {})
        sanitized["tasks"].setdefault("default_timeout", 300)
        sanitized["tasks"].setdefault("max_concurrent", 10)
        sanitized["tasks"].setdefault("retry_count", 3)
        sanitized["tasks"].setdefault("retry_delay", 5)
        
        sanitized.setdefault("logging", {})
        sanitized["logging"].setdefault("max_size", 10485760)  # 10MB
        sanitized["logging"].setdefault("backup_count", 5)
        sanitized["logging"].setdefault("format", "%(asctime)s - %(name)s - %(levelname)s - %(message)s")
        
        sanitized.setdefault("monitoring", {})
        sanitized["monitoring"].setdefault("enabled", False)
        sanitized["monitoring"].setdefault("interval", 60)
        
        return sanitized
    
    @staticmethod
    def merge_configs(base_config: Dict[str, Any], override_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        合并配置
        
        Args:
            base_config: 基础配置
            override_config: 覆盖配置
            
        Returns:
            Dict[str, Any]: 合并后的配置
        """
        def deep_merge(base: Any, override: Any) -> Any:
            if isinstance(base, dict) and isinstance(override, dict):
                result = base.copy()
                for key, value in override.items():
                    if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                        result[key] = deep_merge(result[key], value)
                    else:
                        result[key] = value
                return result
            else:
                return override
        
        return deep_merge(base_config, override_config)


# 全局验证器实例
config_validator = ConfigValidator()
config_sanitizer = ConfigSanitizer()
