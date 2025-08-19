"""
插件市场系统 - 支持插件的发现、安装、更新和依赖管理
"""

import json
import os
import shutil
import tempfile
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime
import requests
import yaml
import hashlib

from ..core.plugin import Plugin
from ..core.config import ConfigManager
from ..utils.logger import Logger


@dataclass
class PluginMetadata:
    """插件元数据"""
    name: str
    version: str
    description: str
    author: str
    homepage: str = ""
    repository: str = ""
    license: str = "MIT"
    tags: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    python_version: str = ">=3.8"
    platforms: List[str] = field(default_factory=lambda: ["windows", "linux", "macos"])
    size: int = 0
    downloads: int = 0
    rating: float = 0.0
    last_updated: str = ""
    checksum: str = ""


@dataclass
class PluginPackage:
    """插件包信息"""
    metadata: PluginMetadata
    download_url: str
    source_url: str
    documentation_url: str = ""
    changelog: str = ""
    readme: str = ""


class PluginMarketplace:
    """
    插件市场 - 提供插件的发现、安装、更新和依赖管理功能
    """
    
    def __init__(self, config_manager: ConfigManager):
        """
        初始化插件市场
        
        Args:
            config_manager: 配置管理器实例
        """
        self.config_manager = config_manager
        self.logger = Logger.get_logger(__name__)
        
        # 市场配置
        self.marketplace_url = self.config_manager.get("marketplace.url", "https://api.desktop-tiny-agent.com")
        self.local_repository = Path(self.config_manager.get("marketplace.local_repository", "~/.desktop-tiny-agent/plugins"))
        self.local_repository = self.local_repository.expanduser()
        
        # 确保本地仓库目录存在
        self.local_repository.mkdir(parents=True, exist_ok=True)
        
        # 缓存
        self._plugin_cache: Dict[str, PluginPackage] = {}
        self._installed_plugins: Dict[str, PluginMetadata] = {}
        self._dependency_graph: Dict[str, Set[str]] = {}
        
        # 加载已安装插件信息
        self._load_installed_plugins()
    
    def search_plugins(self, query: str = "", tags: Optional[List[str]] = None, 
                      author: Optional[str] = None, min_rating: float = 0.0) -> List[PluginPackage]:
        """
        搜索插件
        
        Args:
            query: 搜索查询
            tags: 标签过滤
            author: 作者过滤
            min_rating: 最低评分
            
        Returns:
            List[PluginPackage]: 匹配的插件包列表
        """
        try:
            # 构建搜索参数
            search_params = {
                "q": query,
                "tags": ",".join(tags) if tags else "",
                "author": author or "",
                "min_rating": min_rating,
                "limit": 100
            }
            
            # 发送搜索请求
            response = requests.get(f"{self.marketplace_url}/search", params=search_params, timeout=10)
            response.raise_for_status()
            
            # 解析搜索结果
            search_results = response.json()
            plugins = []
            
            for plugin_data in search_results.get("plugins", []):
                try:
                    metadata = PluginMetadata(**plugin_data["metadata"])
                    plugin_package = PluginPackage(
                        metadata=metadata,
                        download_url=plugin_data["download_url"],
                        source_url=plugin_data["source_url"],
                        documentation_url=plugin_data.get("documentation_url", ""),
                        changelog=plugin_data.get("changelog", ""),
                        readme=plugin_data.get("readme", "")
                    )
                    plugins.append(plugin_package)
                    
                    # 缓存插件信息
                    self._plugin_cache[metadata.name] = plugin_package
                    
                except Exception as e:
                    self.logger.warning(f"解析插件数据失败: {e}")
                    continue
            
            self.logger.info(f"搜索到 {len(plugins)} 个插件")
            return plugins
            
        except Exception as e:
            self.logger.error(f"搜索插件失败: {e}")
            return []
    
    def get_plugin_info(self, plugin_name: str) -> Optional[PluginPackage]:
        """
        获取插件详细信息
        
        Args:
            plugin_name: 插件名称
            
        Returns:
            Optional[PluginPackage]: 插件包信息
        """
        try:
            # 检查缓存
            if plugin_name in self._plugin_cache:
                return self._plugin_cache[plugin_name]
            
            # 从市场获取信息
            response = requests.get(f"{self.marketplace_url}/plugins/{plugin_name}", timeout=10)
            response.raise_for_status()
            
            plugin_data = response.json()
            metadata = PluginMetadata(**plugin_data["metadata"])
            plugin_package = PluginPackage(
                metadata=metadata,
                download_url=plugin_data["download_url"],
                source_url=plugin_data["source_url"],
                documentation_url=plugin_data.get("documentation_url", ""),
                changelog=plugin_data.get("changelog", ""),
                readme=plugin_data.get("readme", "")
            )
            
            # 缓存插件信息
            self._plugin_cache[plugin_name] = plugin_package
            
            return plugin_package
            
        except Exception as e:
            self.logger.error(f"获取插件信息失败: {e}")
            return None
    
    def install_plugin(self, plugin_name: str, version: Optional[str] = None) -> bool:
        """
        安装插件
        
        Args:
            plugin_name: 插件名称
            version: 指定版本，如果为None则安装最新版本
            
        Returns:
            bool: 安装是否成功
        """
        try:
            self.logger.info(f"开始安装插件: {plugin_name}")
            
            # 获取插件信息
            plugin_package = self.get_plugin_info(plugin_name)
            if not plugin_package:
                self.logger.error(f"找不到插件: {plugin_name}")
                return False
            
            # 检查版本
            if version and plugin_package.metadata.version != version:
                self.logger.error(f"请求的版本 {version} 不存在，可用版本: {plugin_package.metadata.version}")
                return False
            
            # 检查依赖
            if not self._check_dependencies(plugin_package.metadata.dependencies):
                self.logger.error(f"插件 {plugin_name} 的依赖不满足")
                return False
            
            # 下载插件
            plugin_file = self._download_plugin(plugin_package)
            if not plugin_file:
                return False
            
            # 验证插件包
            if not self._verify_plugin_package(plugin_file, plugin_package.metadata.checksum):
                self.logger.error(f"插件包验证失败: {plugin_name}")
                os.remove(plugin_file)
                return False
            
            # 解压并安装插件
            if not self._extract_and_install_plugin(plugin_file, plugin_package):
                self.logger.error(f"插件安装失败: {plugin_name}")
                os.remove(plugin_file)
                return False
            
            # 清理下载文件
            os.remove(plugin_file)
            
            # 记录安装信息
            self._record_plugin_installation(plugin_package.metadata)
            
            # 更新依赖图
            self._update_dependency_graph(plugin_package.metadata)
            
            self.logger.info(f"插件 {plugin_name} 安装成功")
            return True
            
        except Exception as e:
            self.logger.error(f"安装插件 {plugin_name} 失败: {e}")
            return False
    
    def uninstall_plugin(self, plugin_name: str) -> bool:
        """
        卸载插件
        
        Args:
            plugin_name: 插件名称
            
        Returns:
            bool: 卸载是否成功
        """
        try:
            self.logger.info(f"开始卸载插件: {plugin_name}")
            
            # 检查插件是否已安装
            if plugin_name not in self._installed_plugins:
                self.logger.warning(f"插件 {plugin_name} 未安装")
                return True
            
            # 检查依赖关系
            dependents = self._get_plugin_dependents(plugin_name)
            if dependents:
                self.logger.error(f"无法卸载插件 {plugin_name}，以下插件依赖它: {', '.join(dependents)}")
                return False
            
            # 删除插件文件
            plugin_dir = self.local_repository / plugin_name
            if plugin_dir.exists():
                shutil.rmtree(plugin_dir)
            
            # 删除安装记录
            self._remove_plugin_installation(plugin_name)
            
            # 更新依赖图
            self._remove_from_dependency_graph(plugin_name)
            
            self.logger.info(f"插件 {plugin_name} 卸载成功")
            return True
            
        except Exception as e:
            self.logger.error(f"卸载插件 {plugin_name} 失败: {e}")
            return False
    
    def update_plugin(self, plugin_name: str) -> bool:
        """
        更新插件
        
        Args:
            plugin_name: 插件名称
            
        Returns:
            bool: 更新是否成功
        """
        try:
            self.logger.info(f"开始更新插件: {plugin_name}")
            
            # 检查插件是否已安装
            if plugin_name not in self._installed_plugins:
                self.logger.error(f"插件 {plugin_name} 未安装")
                return False
            
            # 获取最新版本信息
            latest_plugin = self.get_plugin_info(plugin_name)
            if not latest_plugin:
                return False
            
            current_version = self._installed_plugins[plugin_name].version
            latest_version = latest_plugin.metadata.version
            
            if current_version == latest_version:
                self.logger.info(f"插件 {plugin_name} 已是最新版本: {current_version}")
                return True
            
            self.logger.info(f"发现新版本: {current_version} -> {latest_version}")
            
            # 备份当前版本
            if not self._backup_plugin(plugin_name):
                self.logger.warning(f"备份插件 {plugin_name} 失败")
            
            # 卸载当前版本
            if not self.uninstall_plugin(plugin_name):
                self.logger.error(f"卸载旧版本失败: {plugin_name}")
                return False
            
            # 安装新版本
            if not self.install_plugin(plugin_name, latest_version):
                self.logger.error(f"安装新版本失败: {plugin_name}")
                # 尝试恢复旧版本
                self._restore_plugin_backup(plugin_name)
                return False
            
            self.logger.info(f"插件 {plugin_name} 更新成功: {current_version} -> {latest_version}")
            return True
            
        except Exception as e:
            self.logger.error(f"更新插件 {plugin_name} 失败: {e}")
            return False
    
    def list_installed_plugins(self) -> List[PluginMetadata]:
        """
        列出已安装的插件
        
        Returns:
            List[PluginMetadata]: 已安装插件列表
        """
        return list(self._installed_plugins.values())
    
    def check_for_updates(self) -> List[Dict[str, Any]]:
        """
        检查可用更新
        
        Returns:
            List[Dict[str, Any]]: 可用更新列表
        """
        updates = []
        
        for plugin_name, installed_plugin in self._installed_plugins.items():
            try:
                latest_plugin = self.get_plugin_info(plugin_name)
                if latest_plugin and latest_plugin.metadata.version != installed_plugin.version:
                    updates.append({
                        "plugin_name": plugin_name,
                        "current_version": installed_plugin.version,
                        "latest_version": latest_plugin.metadata.version,
                        "changelog": latest_plugin.changelog,
                        "size": latest_plugin.metadata.size
                    })
            except Exception as e:
                self.logger.warning(f"检查插件 {plugin_name} 更新失败: {e}")
        
        return updates
    
    def get_plugin_dependencies(self, plugin_name: str) -> Dict[str, List[str]]:
        """
        获取插件依赖关系
        
        Args:
            plugin_name: 插件名称
            
        Returns:
            Dict[str, List[str]]: 依赖关系字典
        """
        dependencies = {
            "required": [],
            "optional": [],
            "conflicts": []
        }
        
        if plugin_name in self._installed_plugins:
            plugin_metadata = self._installed_plugins[plugin_name]
            dependencies["required"] = plugin_metadata.dependencies
        
        return dependencies
    
    def _download_plugin(self, plugin_package: PluginPackage) -> Optional[str]:
        """下载插件包"""
        try:
            # 创建临时文件
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".zip")
            temp_file.close()
            
            # 下载插件包
            self.logger.info(f"下载插件包: {plugin_package.download_url}")
            response = requests.get(plugin_package.download_url, stream=True, timeout=30)
            response.raise_for_status()
            
            with open(temp_file.name, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            return temp_file.name
            
        except Exception as e:
            self.logger.error(f"下载插件包失败: {e}")
            return None
    
    def _verify_plugin_package(self, file_path: str, expected_checksum: str) -> bool:
        """验证插件包完整性"""
        try:
            if not expected_checksum:
                self.logger.warning("跳过校验和验证")
                return True
            
            # 计算文件校验和
            with open(file_path, 'rb') as f:
                file_hash = hashlib.sha256(f.read()).hexdigest()
            
            return file_hash == expected_checksum
            
        except Exception as e:
            self.logger.error(f"验证插件包失败: {e}")
            return False
    
    def _extract_and_install_plugin(self, file_path: str, plugin_package: PluginPackage) -> bool:
        """解压并安装插件"""
        try:
            plugin_name = plugin_package.metadata.name
            plugin_dir = self.local_repository / plugin_name
            
            # 创建插件目录
            plugin_dir.mkdir(exist_ok=True)
            
            # 解压插件包
            with zipfile.ZipFile(file_path, 'r') as zip_ref:
                zip_ref.extractall(plugin_dir)
            
            # 验证插件结构
            if not self._validate_plugin_structure(plugin_dir):
                self.logger.error(f"插件结构无效: {plugin_name}")
                shutil.rmtree(plugin_dir)
                return False
            
            self.logger.info(f"插件 {plugin_name} 解压成功")
            return True
            
        except Exception as e:
            self.logger.error(f"解压插件失败: {e}")
            return False
    
    def _validate_plugin_structure(self, plugin_dir: Path) -> bool:
        """验证插件目录结构"""
        try:
            # 检查必需文件
            required_files = ["__init__.py", "plugin.py"]
            for file_name in required_files:
                if not (plugin_dir / file_name).exists():
                    self.logger.error(f"缺少必需文件: {file_name}")
                    return False
            
            # 检查插件类
            plugin_file = plugin_dir / "plugin.py"
            if not self._validate_plugin_class(plugin_file):
                return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"验证插件结构失败: {e}")
            return False
    
    def _validate_plugin_class(self, plugin_file: Path) -> bool:
        """验证插件类定义"""
        try:
            # 这里应该实现更复杂的插件类验证逻辑
            # 目前只是简单检查文件是否存在
            return plugin_file.exists()
        except Exception as e:
            self.logger.error(f"验证插件类失败: {e}")
            return False
    
    def _check_dependencies(self, dependencies: List[str]) -> bool:
        """检查依赖是否满足"""
        try:
            for dep in dependencies:
                if dep not in self._installed_plugins:
                    self.logger.warning(f"依赖插件未安装: {dep}")
                    # 这里可以实现自动安装依赖的逻辑
                    return False
            return True
        except Exception as e:
            self.logger.error(f"检查依赖失败: {e}")
            return False
    
    def _record_plugin_installation(self, metadata: PluginMetadata) -> None:
        """记录插件安装信息"""
        try:
            self._installed_plugins[metadata.name] = metadata
            
            # 保存到文件
            self._save_installed_plugins()
            
        except Exception as e:
            self.logger.error(f"记录插件安装失败: {e}")
    
    def _remove_plugin_installation(self, plugin_name: str) -> None:
        """移除插件安装记录"""
        try:
            if plugin_name in self._installed_plugins:
                del self._installed_plugins[plugin_name]
                self._save_installed_plugins()
                
        except Exception as e:
            self.logger.error(f"移除插件安装记录失败: {e}")
    
    def _save_installed_plugins(self) -> None:
        """保存已安装插件信息"""
        try:
            plugins_file = self.local_repository / "installed_plugins.json"
            
            # 转换为可序列化的格式
            plugins_data = {}
            for name, metadata in self._installed_plugins.items():
                plugins_data[name] = {
                    "name": metadata.name,
                    "version": metadata.version,
                    "description": metadata.description,
                    "author": metadata.author,
                    "homepage": metadata.homepage,
                    "repository": metadata.repository,
                    "license": metadata.license,
                    "tags": metadata.tags,
                    "dependencies": metadata.dependencies,
                    "python_version": metadata.python_version,
                    "platforms": metadata.platforms,
                    "size": metadata.size,
                    "downloads": metadata.downloads,
                    "rating": metadata.rating,
                    "last_updated": metadata.last_updated,
                    "checksum": metadata.checksum,
                    "installed_at": datetime.now().isoformat()
                }
            
            with open(plugins_file, 'w', encoding='utf-8') as f:
                json.dump(plugins_data, f, indent=2, ensure_ascii=False)
                
        except Exception as e:
            self.logger.error(f"保存已安装插件信息失败: {e}")
    
    def _load_installed_plugins(self) -> None:
        """加载已安装插件信息"""
        try:
            plugins_file = self.local_repository / "installed_plugins.json"
            
            if not plugins_file.exists():
                return
            
            with open(plugins_file, 'r', encoding='utf-8') as f:
                plugins_data = json.load(f)
            
            for name, data in plugins_data.items():
                try:
                    metadata = PluginMetadata(
                        name=data["name"],
                        version=data["version"],
                        description=data["description"],
                        author=data["author"],
                        homepage=data.get("homepage", ""),
                        repository=data.get("repository", ""),
                        license=data.get("license", "MIT"),
                        tags=data.get("tags", []),
                        dependencies=data.get("dependencies", []),
                        python_version=data.get("python_version", ">=3.8"),
                        platforms=data.get("platforms", ["windows", "linux", "macos"]),
                        size=data.get("size", 0),
                        downloads=data.get("downloads", 0),
                        rating=data.get("rating", 0.0),
                        last_updated=data.get("last_updated", ""),
                        checksum=data.get("checksum", "")
                    )
                    self._installed_plugins[name] = metadata
                    
                except Exception as e:
                    self.logger.warning(f"加载插件信息失败 {name}: {e}")
            
            self.logger.info(f"加载了 {len(self._installed_plugins)} 个已安装插件")
            
        except Exception as e:
            self.logger.error(f"加载已安装插件信息失败: {e}")
    
    def _update_dependency_graph(self, metadata: PluginMetadata) -> None:
        """更新依赖图"""
        try:
            self._dependency_graph[metadata.name] = set(metadata.dependencies)
            
            # 更新反向依赖
            for dep in metadata.dependencies:
                if dep not in self._dependency_graph:
                    self._dependency_graph[dep] = set()
                self._dependency_graph[dep].add(metadata.name)
                
        except Exception as e:
            self.logger.error(f"更新依赖图失败: {e}")
    
    def _remove_from_dependency_graph(self, plugin_name: str) -> None:
        """从依赖图中移除插件"""
        try:
            # 移除直接依赖
            if plugin_name in self._dependency_graph:
                del self._dependency_graph[plugin_name]
            
            # 从其他插件的依赖中移除
            for deps in self._dependency_graph.values():
                deps.discard(plugin_name)
                
        except Exception as e:
            self.logger.error(f"从依赖图中移除插件失败: {e}")
    
    def _get_plugin_dependents(self, plugin_name: str) -> List[str]:
        """获取依赖指定插件的插件列表"""
        try:
            dependents = []
            for name, deps in self._dependency_graph.items():
                if plugin_name in deps:
                    dependents.append(name)
            return dependents
        except Exception as e:
            self.logger.error(f"获取插件依赖失败: {e}")
            return []
    
    def _backup_plugin(self, plugin_name: str) -> bool:
        """备份插件"""
        try:
            plugin_dir = self.local_repository / plugin_name
            backup_dir = self.local_repository / f"{plugin_name}_backup"
            
            if plugin_dir.exists():
                if backup_dir.exists():
                    shutil.rmtree(backup_dir)
                shutil.copytree(plugin_dir, backup_dir)
                return True
            return False
            
        except Exception as e:
            self.logger.error(f"备份插件失败: {e}")
            return False
    
    def _restore_plugin_backup(self, plugin_name: str) -> bool:
        """恢复插件备份"""
        try:
            plugin_dir = self.local_repository / plugin_name
            backup_dir = self.local_repository / f"{plugin_name}_backup"
            
            if backup_dir.exists():
                if plugin_dir.exists():
                    shutil.rmtree(plugin_dir)
                shutil.move(str(backup_dir), str(plugin_dir))
                return True
            return False
            
        except Exception as e:
            self.logger.error(f"恢复插件备份失败: {e}")
            return False
