#!/usr/bin/env python3
"""
配置验证脚本
用于验证 Desktop Tiny Agent 配置文件的正确性
"""

import os
import sys
import yaml
from pathlib import Path
from typing import Dict, Any, List

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "src"))

try:
    from desktop_tiny_agent.core.config import AgentConfig, ConfigManager
    from desktop_tiny_agent.utils.logger import Logger
except ImportError:
    print("错误：无法导入必要的模块，请确保在正确的环境中运行此脚本")
    sys.exit(1)


class ConfigValidator:
    """配置验证器"""
    
    def __init__(self):
        self.logger = Logger.get_logger(__name__)
        self.errors = []
        self.warnings = []
        
    def validate_yaml_syntax(self, config_path: Path) -> bool:
        """验证 YAML 语法"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                yaml.safe_load(f)
            return True
        except yaml.YAMLError as e:
            self.errors.append(f"YAML 语法错误 ({config_path}): {e}")
            return False
        except Exception as e:
            self.errors.append(f"读取配置文件失败 ({config_path}): {e}")
            return False
    
    def validate_agent_config(self, config_path: Path) -> bool:
        """验证 agent_config.yaml"""
        try:
            config_manager = ConfigManager(config_path)
            # 如果配置加载成功，说明基本结构正确
            return True
        except Exception as e:
            self.errors.append(f"agent_config.yaml 验证失败: {e}")
            return False
    
    def validate_advanced_config(self, config_path: Path) -> bool:
        """验证 advanced_config.yaml"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            
            # 检查必要的顶级配置项
            required_sections = ['agent', 'scheduler', 'web', 'plugins']
            for section in required_sections:
                if section not in config:
                    self.warnings.append(f"缺少配置节: {section}")
            
            # 检查 agent 配置
            if 'agent' in config:
                agent_config = config['agent']
                if 'ai' in agent_config and agent_config['ai'].get('enabled'):
                    if not agent_config['ai'].get('openai_api_key'):
                        self.warnings.append("AI 功能已启用但未设置 OpenAI API 密钥")
            
            # 检查 web 配置
            if 'web' in config:
                web_config = config['web']
                if web_config.get('enabled'):
                    if not web_config.get('secret_key') or web_config['secret_key'] == '${WEB_SECRET_KEY}':
                        self.warnings.append("Web 服务已启用但未设置密钥")
            
            return True
        except Exception as e:
            self.errors.append(f"advanced_config.yaml 验证失败: {e}")
            return False
    
    def check_environment_variables(self) -> None:
        """检查环境变量"""
        required_vars = [
            'OPENAI_API_KEY',
            'WEB_SECRET_KEY',
            'JWT_SECRET'
        ]
        
        for var in required_vars:
            if not os.getenv(var):
                self.warnings.append(f"环境变量未设置: {var}")
    
    def validate_all(self, config_dir: Path) -> bool:
        """验证所有配置文件"""
        print("开始验证配置文件...")
        
        # 验证 agent_config.yaml
        agent_config_path = config_dir / "agent_config.yaml"
        if agent_config_path.exists():
            print(f"验证 {agent_config_path.name}...")
            if not self.validate_yaml_syntax(agent_config_path):
                return False
            if not self.validate_agent_config(agent_config_path):
                return False
        else:
            self.errors.append("agent_config.yaml 文件不存在")
        
        # 验证 advanced_config.yaml
        advanced_config_path = config_dir / "advanced_config.yaml"
        if advanced_config_path.exists():
            print(f"验证 {advanced_config_path.name}...")
            if not self.validate_yaml_syntax(advanced_config_path):
                return False
            if not self.validate_advanced_config(advanced_config_path):
                return False
        else:
            self.warnings.append("advanced_config.yaml 文件不存在")
        
        # 检查环境变量
        print("检查环境变量...")
        self.check_environment_variables()
        
        return len(self.errors) == 0
    
    def print_results(self) -> None:
        """打印验证结果"""
        print("\n" + "="*50)
        print("配置验证结果")
        print("="*50)
        
        if self.errors:
            print(f"\n❌ 发现 {len(self.errors)} 个错误:")
            for error in self.errors:
                print(f"  • {error}")
        
        if self.warnings:
            print(f"\n⚠️  发现 {len(self.warnings)} 个警告:")
            for warning in self.warnings:
                print(f"  • {warning}")
        
        if not self.errors and not self.warnings:
            print("\n✅ 所有配置验证通过！")
        elif not self.errors:
            print(f"\n✅ 配置验证通过，但有 {len(self.warnings)} 个警告")
        else:
            print(f"\n❌ 配置验证失败，发现 {len(self.errors)} 个错误")


def main():
    """主函数"""
    config_dir = Path(__file__).parent
    
    validator = ConfigValidator()
    success = validator.validate_all(config_dir)
    validator.print_results()
    
    if not success:
        sys.exit(1)


if __name__ == "__main__":
    main()
