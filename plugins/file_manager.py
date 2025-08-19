"""
文件管理插件 - 提供文件系统操作功能
"""

import os
import shutil
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Optional
from datetime import datetime

from desktop_tiny_agent import Plugin


class FileManagerPlugin(Plugin):
    """文件管理插件"""
    
    name = "file_manager"
    version = "1.0.0"
    description = "提供文件系统操作功能，包括文件搜索、复制、移动、删除等"
    author = "Desktop Tiny Agent Team"
    dependencies = []
    
    def __init__(self):
        super().__init__()
        self._supported_extensions = {
            'text': ['.txt', '.md', '.py', '.js', '.html', '.css', '.json', '.xml', '.yaml', '.yml'],
            'image': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp'],
            'video': ['.mp4', '.avi', '.mov', '.wmv', '.flv', '.mkv', '.webm'],
            'audio': ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.wma'],
            'document': ['.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx']
        }
    
    def on_load(self) -> bool:
        """插件加载时调用"""
        try:
            self.logger.info("文件管理插件加载成功")
            self._initialized = True
            return True
        except Exception as e:
            self.logger.error(f"文件管理插件加载失败: {e}")
            return False
    
    def on_unload(self) -> bool:
        """插件卸载时调用"""
        try:
            self.logger.info("文件管理插件卸载成功")
            return True
        except Exception as e:
            self.logger.error(f"文件管理插件卸载失败: {e}")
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
        if task_name == "list_directory":
            return self.list_directory(**kwargs)
        elif task_name == "search_files":
            return self.search_files(**kwargs)
        elif task_name == "copy_file":
            return self.copy_file(**kwargs)
        elif task_name == "move_file":
            return self.move_file(**kwargs)
        elif task_name == "delete_file":
            return self.delete_file(**kwargs)
        elif task_name == "create_directory":
            return self.create_directory(**kwargs)
        elif task_name == "get_file_info":
            return self.get_file_info(**kwargs)
        elif task_name == "calculate_hash":
            return self.calculate_hash(**kwargs)
        elif task_name == "backup_file":
            return self.backup_file(**kwargs)
        elif task_name == "organize_files":
            return self.organize_files(**kwargs)
        else:
            self.logger.warning(f"未知任务: {task_name}")
            return None
    
    def get_tasks(self) -> List[Dict[str, Any]]:
        """获取插件提供的任务列表"""
        return [
            {
                "name": "list_directory",
                "description": "列出目录内容",
                "parameters": {
                    "path": "目录路径",
                    "recursive": "是否递归列出子目录"
                }
            },
            {
                "name": "search_files",
                "description": "搜索文件",
                "parameters": {
                    "path": "搜索路径",
                    "pattern": "搜索模式",
                    "file_type": "文件类型过滤"
                }
            },
            {
                "name": "copy_file",
                "description": "复制文件",
                "parameters": {
                    "source": "源文件路径",
                    "destination": "目标路径"
                }
            },
            {
                "name": "move_file",
                "description": "移动文件",
                "parameters": {
                    "source": "源文件路径",
                    "destination": "目标路径"
                }
            },
            {
                "name": "delete_file",
                "description": "删除文件",
                "parameters": {
                    "path": "文件路径",
                    "recursive": "是否递归删除目录"
                }
            },
            {
                "name": "create_directory",
                "description": "创建目录",
                "parameters": {
                    "path": "目录路径",
                    "parents": "是否创建父目录"
                }
            },
            {
                "name": "get_file_info",
                "description": "获取文件信息",
                "parameters": {
                    "path": "文件路径"
                }
            },
            {
                "name": "calculate_hash",
                "description": "计算文件哈希值",
                "parameters": {
                    "path": "文件路径",
                    "algorithm": "哈希算法 (md5, sha1, sha256)"
                }
            },
            {
                "name": "backup_file",
                "description": "备份文件",
                "parameters": {
                    "path": "文件路径",
                    "backup_dir": "备份目录"
                }
            },
            {
                "name": "organize_files",
                "description": "整理文件",
                "parameters": {
                    "path": "目录路径",
                    "by_type": "是否按类型整理"
                }
            }
        ]
    
    def list_directory(self, path: str, recursive: bool = False) -> Dict[str, Any]:
        """列出目录内容"""
        try:
            directory = Path(path)
            if not directory.exists():
                return {"error": f"目录不存在: {path}"}
            
            if not directory.is_dir():
                return {"error": f"路径不是目录: {path}"}
            
            result = {
                "path": str(directory.absolute()),
                "items": [],
                "total_files": 0,
                "total_dirs": 0,
                "total_size": 0
            }
            
            if recursive:
                for item in directory.rglob('*'):
                    self._add_item_to_result(result, item)
            else:
                for item in directory.iterdir():
                    self._add_item_to_result(result, item)
            
            return result
            
        except Exception as e:
            self.logger.error(f"列出目录失败: {e}")
            return {"error": str(e)}
    
    def _add_item_to_result(self, result: Dict[str, Any], item: Path) -> None:
        """添加项目到结果中"""
        try:
            item_info = {
                "name": item.name,
                "path": str(item),
                "is_file": item.is_file(),
                "is_dir": item.is_dir(),
                "size": item.stat().st_size if item.is_file() else 0,
                "modified": datetime.fromtimestamp(item.stat().st_mtime).isoformat()
            }
            
            result["items"].append(item_info)
            
            if item.is_file():
                result["total_files"] += 1
                result["total_size"] += item_info["size"]
            else:
                result["total_dirs"] += 1
                
        except Exception as e:
            self.logger.warning(f"获取项目信息失败: {item}, 错误: {e}")
    
    def search_files(self, path: str, pattern: str = "*", file_type: Optional[str] = None) -> Dict[str, Any]:
        """搜索文件"""
        try:
            search_path = Path(path)
            if not search_path.exists():
                return {"error": f"搜索路径不存在: {path}"}
            
            # 构建搜索模式
            if file_type and file_type in self._supported_extensions:
                extensions = self._supported_extensions[file_type]
                search_patterns = [f"*{ext}" for ext in extensions]
            else:
                search_patterns = [pattern]
            
            found_files = []
            
            for search_pattern in search_patterns:
                for file_path in search_path.rglob(search_pattern):
                    if file_path.is_file():
                        file_info = {
                            "name": file_path.name,
                            "path": str(file_path),
                            "size": file_path.stat().st_size,
                            "modified": datetime.fromtimestamp(file_path.stat().st_mtime).isoformat()
                        }
                        found_files.append(file_info)
            
            return {
                "search_path": path,
                "pattern": pattern,
                "file_type": file_type,
                "found_files": found_files,
                "total_count": len(found_files)
            }
            
        except Exception as e:
            self.logger.error(f"搜索文件失败: {e}")
            return {"error": str(e)}
    
    def copy_file(self, source: str, destination: str) -> Dict[str, Any]:
        """复制文件"""
        try:
            source_path = Path(source)
            dest_path = Path(destination)
            
            if not source_path.exists():
                return {"error": f"源文件不存在: {source}"}
            
            # 如果目标是目录，则使用原文件名
            if dest_path.is_dir():
                dest_path = dest_path / source_path.name
            
            # 确保目标目录存在
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 复制文件
            shutil.copy2(source_path, dest_path)
            
            return {
                "success": True,
                "source": str(source_path),
                "destination": str(dest_path),
                "copied_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"复制文件失败: {e}")
            return {"error": str(e)}
    
    def move_file(self, source: str, destination: str) -> Dict[str, Any]:
        """移动文件"""
        try:
            source_path = Path(source)
            dest_path = Path(destination)
            
            if not source_path.exists():
                return {"error": f"源文件不存在: {source}"}
            
            # 如果目标是目录，则使用原文件名
            if dest_path.is_dir():
                dest_path = dest_path / source_path.name
            
            # 确保目标目录存在
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 移动文件
            shutil.move(str(source_path), str(dest_path))
            
            return {
                "success": True,
                "source": str(source_path),
                "destination": str(dest_path),
                "moved_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"移动文件失败: {e}")
            return {"error": str(e)}
    
    def delete_file(self, path: str, recursive: bool = False) -> Dict[str, Any]:
        """删除文件或目录"""
        try:
            target_path = Path(path)
            
            if not target_path.exists():
                return {"error": f"路径不存在: {path}"}
            
            if target_path.is_file():
                target_path.unlink()
                action = "删除文件"
            elif target_path.is_dir():
                if recursive:
                    shutil.rmtree(target_path)
                    action = "删除目录（递归）"
                else:
                    target_path.rmdir()
                    action = "删除目录"
            else:
                return {"error": f"未知路径类型: {path}"}
            
            return {
                "success": True,
                "path": path,
                "action": action,
                "deleted_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"删除失败: {e}")
            return {"error": str(e)}
    
    def create_directory(self, path: str, parents: bool = False) -> Dict[str, Any]:
        """创建目录"""
        try:
            directory = Path(path)
            
            if directory.exists():
                if directory.is_dir():
                    return {"warning": f"目录已存在: {path}"}
                else:
                    return {"error": f"路径已存在但不是目录: {path}"}
            
            directory.mkdir(parents=parents, exist_ok=True)
            
            return {
                "success": True,
                "path": str(directory.absolute()),
                "created_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"创建目录失败: {e}")
            return {"error": str(e)}
    
    def get_file_info(self, path: str) -> Dict[str, Any]:
        """获取文件信息"""
        try:
            file_path = Path(path)
            
            if not file_path.exists():
                return {"error": f"文件不存在: {path}"}
            
            stat = file_path.stat()
            
            return {
                "name": file_path.name,
                "path": str(file_path.absolute()),
                "size": stat.st_size,
                "is_file": file_path.is_file(),
                "is_dir": file_path.is_dir(),
                "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "accessed": datetime.fromtimestamp(stat.st_atime).isoformat(),
                "permissions": oct(stat.st_mode)[-3:],
                "extension": file_path.suffix if file_path.is_file() else None
            }
            
        except Exception as e:
            self.logger.error(f"获取文件信息失败: {e}")
            return {"error": str(e)}
    
    def calculate_hash(self, path: str, algorithm: str = "sha256") -> Dict[str, Any]:
        """计算文件哈希值"""
        try:
            file_path = Path(path)
            
            if not file_path.exists():
                return {"error": f"文件不存在: {path}"}
            
            if not file_path.is_file():
                return {"error": f"路径不是文件: {path}"}
            
            # 支持的哈希算法
            hash_functions = {
                "md5": hashlib.md5,
                "sha1": hashlib.sha1,
                "sha256": hashlib.sha256
            }
            
            if algorithm not in hash_functions:
                return {"error": f"不支持的哈希算法: {algorithm}"}
            
            hash_func = hash_functions[algorithm]()
            
            # 计算哈希值
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_func.update(chunk)
            
            return {
                "success": True,
                "file": str(file_path),
                "algorithm": algorithm,
                "hash": hash_func.hexdigest(),
                "calculated_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"计算哈希值失败: {e}")
            return {"error": str(e)}
    
    def backup_file(self, path: str, backup_dir: Optional[str] = None) -> Dict[str, Any]:
        """备份文件"""
        try:
            source_path = Path(path)
            
            if not source_path.exists():
                return {"error": f"源文件不存在: {path}"}
            
            # 确定备份目录
            if backup_dir is None:
                backup_dir = source_path.parent / "backup"
            else:
                backup_dir = Path(backup_dir)
            
            # 创建备份目录
            backup_dir.mkdir(parents=True, exist_ok=True)
            
            # 生成备份文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"{source_path.stem}_{timestamp}{source_path.suffix}"
            backup_path = backup_dir / backup_name
            
            # 复制文件
            shutil.copy2(source_path, backup_path)
            
            return {
                "success": True,
                "source": str(source_path),
                "backup": str(backup_path),
                "backed_up_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"备份文件失败: {e}")
            return {"error": str(e)}
    
    def organize_files(self, path: str, by_type: bool = True) -> Dict[str, Any]:
        """整理文件"""
        try:
            directory = Path(path)
            
            if not directory.exists() or not directory.is_dir():
                return {"error": f"目录不存在: {path}"}
            
            if not by_type:
                return {"error": "目前只支持按类型整理"}
            
            organized = {}
            moved_count = 0
            
            for file_path in directory.iterdir():
                if file_path.is_file():
                    # 确定文件类型
                    file_type = self._get_file_type(file_path)
                    
                    if file_type:
                        # 创建类型目录
                        type_dir = directory / file_type
                        type_dir.mkdir(exist_ok=True)
                        
                        # 移动文件
                        dest_path = type_dir / file_path.name
                        if not dest_path.exists():
                            shutil.move(str(file_path), str(dest_path))
                            moved_count += 1
                        
                        if file_type not in organized:
                            organized[file_type] = []
                        organized[file_type].append(str(dest_path))
            
            return {
                "success": True,
                "directory": str(directory),
                "organized": organized,
                "moved_count": moved_count,
                "organized_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"整理文件失败: {e}")
            return {"error": str(e)}
    
    def _get_file_type(self, file_path: Path) -> Optional[str]:
        """获取文件类型"""
        extension = file_path.suffix.lower()
        
        for file_type, extensions in self._supported_extensions.items():
            if extension in extensions:
                return file_type
        
        return "other"
    
    def get_config_schema(self) -> Dict[str, Any]:
        """获取插件配置模式"""
        return {
            "default_backup_dir": {
                "type": "string",
                "default": "backup",
                "description": "默认备份目录"
            },
            "supported_extensions": {
                "type": "object",
                "description": "支持的文件扩展名"
            },
            "max_file_size": {
                "type": "integer",
                "default": 100 * 1024 * 1024,  # 100MB
                "description": "最大文件大小（字节）"
            },
            "enable_logging": {
                "type": "boolean",
                "default": True,
                "description": "是否启用操作日志"
            }
        }
