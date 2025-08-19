"""
AI 增强模块 - 为 Desktop Tiny Agent 提供智能功能
"""

import json
import re
from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import openai
from .config import ConfigManager
from ..utils.logger import Logger


class TaskType(Enum):
    """任务类型枚举"""
    FILE_OPERATION = "file_operation"
    SYSTEM_MONITOR = "system_monitor"
    NETWORK = "network"
    AUTOMATION = "automation"
    UNKNOWN = "unknown"


@dataclass
class ParsedTask:
    """解析后的任务信息"""
    task_type: TaskType
    task_name: str
    parameters: Dict[str, Any]
    confidence: float
    suggested_plugins: List[str]
    natural_language: str


class AIEnhancer:
    """
    AI 增强器 - 提供智能任务解析、推荐和优化功能
    """
    
    def __init__(self, config_manager: ConfigManager):
        """
        初始化 AI 增强器
        
        Args:
            config_manager: 配置管理器实例
        """
        self.config_manager = config_manager
        self.logger = Logger.get_logger(__name__)
        
        # AI 配置
        self.openai_api_key = self.config_manager.get("ai.openai_api_key", "")
        self.model_name = self.config_manager.get("ai.model_name", "gpt-3.5-turbo")
        self.enable_ai = self.config_manager.get("ai.enabled", False)
        
        # 任务模式库
        self.task_patterns = self._load_task_patterns()
        
        # 用户行为历史
        self.user_history = []
        
        if self.enable_ai and self.openai_api_key:
            try:
                openai.api_key = self.openai_api_key
                self.logger.info("AI 增强功能已启用")
            except Exception as e:
                self.logger.warning(f"AI 配置失败: {e}")
                self.enable_ai = False
    
    def parse_natural_language(self, user_input: str) -> ParsedTask:
        """
        解析自然语言输入，转换为结构化任务
        
        Args:
            user_input: 用户自然语言输入
            
        Returns:
            ParsedTask: 解析后的任务信息
        """
        try:
            if self.enable_ai and self.openai_api_key:
                return self._parse_with_ai(user_input)
            else:
                return self._parse_with_patterns(user_input)
        except Exception as e:
            self.logger.error(f"解析自然语言失败: {e}")
            return self._create_unknown_task(user_input)
    
    def recommend_tasks(self, context: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        基于上下文推荐相关任务
        
        Args:
            context: 上下文信息
            
        Returns:
            List[Dict[str, Any]]: 推荐的任务列表
        """
        try:
            recommendations = []
            
            # 基于时间推荐
            time_based = self._get_time_based_recommendations()
            recommendations.extend(time_based)
            
            # 基于用户历史推荐
            history_based = self._get_history_based_recommendations()
            recommendations.extend(history_based)
            
            # 基于系统状态推荐
            system_based = self._get_system_based_recommendations()
            recommendations.extend(system_based)
            
            # 去重并排序
            unique_recommendations = self._deduplicate_recommendations(recommendations)
            sorted_recommendations = sorted(
                unique_recommendations, 
                key=lambda x: x.get('priority', 0), 
                reverse=True
            )
            
            return sorted_recommendations[:10]  # 返回前10个推荐
            
        except Exception as e:
            self.logger.error(f"生成任务推荐失败: {e}")
            return []
    
    def optimize_task_execution(self, task_name: str, execution_history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        基于执行历史优化任务执行策略
        
        Args:
            task_name: 任务名称
            execution_history: 执行历史记录
            
        Returns:
            Dict[str, Any]: 优化建议
        """
        try:
            if not execution_history:
                return {"message": "没有执行历史数据"}
            
            # 分析执行时间
            execution_times = [record.get('execution_time', 0) for record in execution_history]
            avg_time = sum(execution_times) / len(execution_times) if execution_times else 0
            
            # 分析成功率
            success_count = sum(1 for record in execution_history if record.get('success', False))
            success_rate = success_count / len(execution_history) if execution_history else 0
            
            # 分析资源使用
            resource_usage = self._analyze_resource_usage(execution_history)
            
            # 生成优化建议
            suggestions = []
            
            if avg_time > 30:  # 如果平均执行时间超过30秒
                suggestions.append("考虑将任务拆分为更小的子任务")
                suggestions.append("检查是否有不必要的I/O操作")
            
            if success_rate < 0.9:  # 如果成功率低于90%
                suggestions.append("增加错误处理和重试机制")
                suggestions.append("检查任务依赖和前置条件")
            
            if resource_usage.get('cpu_high', False):
                suggestions.append("优化算法复杂度或使用异步处理")
            
            if resource_usage.get('memory_high', False):
                suggestions.append("检查内存泄漏，优化数据结构")
            
            return {
                "task_name": task_name,
                "execution_count": len(execution_history),
                "average_execution_time": avg_time,
                "success_rate": success_rate,
                "resource_usage": resource_usage,
                "optimization_suggestions": suggestions,
                "recommended_timeout": max(avg_time * 1.5, 60),  # 建议超时时间
                "recommended_retry_count": 3 if success_rate < 0.8 else 1
            }
            
        except Exception as e:
            self.logger.error(f"优化任务执行失败: {e}")
            return {"error": str(e)}
    
    def learn_from_execution(self, task_name: str, execution_result: Dict[str, Any]) -> None:
        """
        从任务执行结果中学习，更新用户行为模型
        
        Args:
            task_name: 任务名称
            execution_result: 执行结果
        """
        try:
            learning_record = {
                "task_name": task_name,
                "timestamp": execution_result.get("timestamp", ""),
                "success": execution_result.get("success", False),
                "execution_time": execution_result.get("execution_time", 0),
                "user_satisfaction": execution_result.get("user_satisfaction", 0),
                "context": execution_result.get("context", {})
            }
            
            self.user_history.append(learning_record)
            
            # 保持历史记录在合理范围内
            if len(self.user_history) > 1000:
                self.user_history = self.user_history[-500:]
            
            self.logger.debug(f"已学习任务执行记录: {task_name}")
            
        except Exception as e:
            self.logger.error(f"学习执行记录失败: {e}")
    
    def _parse_with_ai(self, user_input: str) -> ParsedTask:
        """使用 AI 模型解析自然语言"""
        try:
            # 构建提示词
            prompt = f"""
            请分析以下用户输入，将其转换为桌面自动化任务：
            
            用户输入: {user_input}
            
            请返回JSON格式的解析结果，包含以下字段：
            - task_type: 任务类型 (file_operation, system_monitor, network, automation)
            - task_name: 具体任务名称
            - parameters: 任务参数字典
            - confidence: 解析置信度 (0-1)
            - suggested_plugins: 建议使用的插件列表
            """
            
            response = openai.ChatCompletion.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "你是一个桌面自动化任务解析专家"},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.3
            )
            
            # 解析 AI 响应
            ai_response = response.choices[0].message.content
            parsed_data = json.loads(ai_response)
            
            return ParsedTask(
                task_type=TaskType(parsed_data.get("task_type", "unknown")),
                task_name=parsed_data.get("task_name", ""),
                parameters=parsed_data.get("parameters", {}),
                confidence=parsed_data.get("confidence", 0.5),
                suggested_plugins=parsed_data.get("suggested_plugins", []),
                natural_language=user_input
            )
            
        except Exception as e:
            self.logger.error(f"AI 解析失败: {e}")
            return self._parse_with_patterns(user_input)
    
    def _parse_with_patterns(self, user_input: str) -> ParsedTask:
        """使用模式匹配解析自然语言"""
        user_input_lower = user_input.lower()
        
        # 文件操作模式
        if any(word in user_input_lower for word in ["复制", "copy", "移动", "move", "删除", "delete"]):
            return ParsedTask(
                task_type=TaskType.FILE_OPERATION,
                task_name="file_operation",
                parameters={"action": "copy" if "复制" in user_input_lower else "move" if "移动" in user_input_lower else "delete"},
                confidence=0.8,
                suggested_plugins=["file_manager"],
                natural_language=user_input
            )
        
        # 系统监控模式
        if any(word in user_input_lower for word in ["监控", "monitor", "状态", "status", "性能", "performance"]):
            return ParsedTask(
                task_type=TaskType.SYSTEM_MONITOR,
                task_name="system_monitor",
                parameters={"monitor_type": "general"},
                confidence=0.7,
                suggested_plugins=["system_monitor"],
                natural_language=user_input
            )
        
        # 默认返回未知任务
        return self._create_unknown_task(user_input)
    
    def _create_unknown_task(self, user_input: str) -> ParsedTask:
        """创建未知任务"""
        return ParsedTask(
            task_type=TaskType.UNKNOWN,
            task_name="unknown_task",
            parameters={"raw_input": user_input},
            confidence=0.1,
            suggested_plugins=[],
            natural_language=user_input
        )
    
    def _load_task_patterns(self) -> Dict[str, List[str]]:
        """加载任务模式库"""
        return {
            "file_operation": [
                r"复制.*文件", r"移动.*文件", r"删除.*文件",
                r"copy.*file", r"move.*file", r"delete.*file"
            ],
            "system_monitor": [
                r"监控.*系统", r"查看.*状态", r"检查.*性能",
                r"monitor.*system", r"check.*status", r"view.*performance"
            ],
            "network": [
                r"网络.*连接", r"下载.*文件", r"上传.*文件",
                r"network.*connect", r"download.*file", r"upload.*file"
            ]
        }
    
    def _get_time_based_recommendations(self) -> List[Dict[str, Any]]:
        """基于时间生成推荐"""
        from datetime import datetime, time
        
        current_time = datetime.now().time()
        recommendations = []
        
        # 早上推荐
        if time(6, 0) <= current_time <= time(9, 0):
            recommendations.append({
                "task_name": "system_health_check",
                "description": "早晨系统健康检查",
                "priority": 8,
                "reason": "每日例行检查"
            })
        
        # 晚上推荐
        if time(18, 0) <= current_time <= time(21, 0):
            recommendations.append({
                "task_name": "backup_important_files",
                "description": "备份重要文件",
                "priority": 7,
                "reason": "工作结束后的数据保护"
            })
        
        return recommendations
    
    def _get_history_based_recommendations(self) -> List[Dict[str, Any]]:
        """基于用户历史生成推荐"""
        if not self.user_history:
            return []
        
        # 分析常用任务
        task_counts = {}
        for record in self.user_history:
            task_name = record.get("task_name", "")
            if task_name:
                task_counts[task_name] = task_counts.get(task_name, 0) + 1
        
        # 生成推荐
        recommendations = []
        for task_name, count in sorted(task_counts.items(), key=lambda x: x[1], reverse=True)[:5]:
            if count >= 3:  # 使用超过3次的任务
                recommendations.append({
                    "task_name": task_name,
                    "description": f"常用任务 (已使用{count}次)",
                    "priority": 6,
                    "reason": "基于使用频率推荐"
                })
        
        return recommendations
    
    def _get_system_based_recommendations(self) -> List[Dict[str, Any]]:
        """基于系统状态生成推荐"""
        recommendations = []
        
        try:
            import psutil
            
            # 检查磁盘空间
            disk_usage = psutil.disk_usage('/')
            if disk_usage.percent > 80:
                recommendations.append({
                    "task_name": "cleanup_disk",
                    "description": "清理磁盘空间",
                    "priority": 9,
                    "reason": f"磁盘使用率: {disk_usage.percent:.1f}%"
                })
            
            # 检查内存使用
            memory = psutil.virtual_memory()
            if memory.percent > 85:
                recommendations.append({
                    "task_name": "optimize_memory",
                    "description": "优化内存使用",
                    "priority": 8,
                    "reason": f"内存使用率: {memory.percent:.1f}%"
                })
                
        except ImportError:
            pass
        
        return recommendations
    
    def _deduplicate_recommendations(self, recommendations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """去重推荐列表"""
        seen = set()
        unique_recommendations = []
        
        for rec in recommendations:
            task_key = rec.get("task_name", "")
            if task_key and task_key not in seen:
                seen.add(task_key)
                unique_recommendations.append(rec)
        
        return unique_recommendations
    
    def _analyze_resource_usage(self, execution_history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析资源使用情况"""
        cpu_usage = []
        memory_usage = []
        
        for record in execution_history:
            if 'cpu_usage' in record:
                cpu_usage.append(record['cpu_usage'])
            if 'memory_usage' in record:
                memory_usage.append(record['memory_usage'])
        
        avg_cpu = sum(cpu_usage) / len(cpu_usage) if cpu_usage else 0
        avg_memory = sum(memory_usage) / len(memory_usage) if memory_usage else 0
        
        return {
            "cpu_high": avg_cpu > 70,
            "memory_high": avg_memory > 80,
            "avg_cpu_usage": avg_cpu,
            "avg_memory_usage": avg_memory
        }
