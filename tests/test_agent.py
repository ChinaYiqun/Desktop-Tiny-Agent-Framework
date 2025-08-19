"""
Agent 类测试
"""

import pytest
import asyncio
import tempfile
import shutil
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

from desktop_tiny_agent import Agent
from desktop_tiny_agent.core.config import ConfigManager
from desktop_tiny_agent.core.plugin import PluginManager
from desktop_tiny_agent.core.task import TaskScheduler


class TestAgent:
    """Agent 类测试"""
    
    @pytest.fixture
    def temp_dir(self):
        """创建临时目录"""
        temp_dir = tempfile.mkdtemp()
        yield Path(temp_dir)
        shutil.rmtree(temp_dir)
    
    @pytest.fixture
    def mock_config_manager(self):
        """模拟配置管理器"""
        config = Mock(spec=ConfigManager)
        config.is_loaded.return_value = True
        return config
    
    @pytest.fixture
    def mock_plugin_manager(self):
        """模拟插件管理器"""
        plugin_manager = Mock(spec=PluginManager)
        plugin_manager.load_plugin.return_value = True
        plugin_manager.load_plugins_from_directory.return_value = ["test_plugin"]
        plugin_manager.start.return_value = True
        plugin_manager.stop.return_value = True
        plugin_manager.list_plugins.return_value = []
        plugin_manager.reload_plugins.return_value = True
        return plugin_manager
    
    @pytest.fixture
    def mock_task_scheduler(self):
        """模拟任务调度器"""
        task_scheduler = Mock(spec=TaskScheduler)
        task_scheduler.start.return_value = True
        task_scheduler.stop.return_value = True
        task_scheduler.execute_task.return_value = {"result": "success"}
        task_scheduler.schedule_task.return_value = True
        task_scheduler.list_tasks.return_value = []
        return task_scheduler
    
    @pytest.fixture
    def agent(self, mock_config_manager, mock_plugin_manager, mock_task_scheduler):
        """创建测试用的Agent实例"""
        with patch('desktop_tiny_agent.core.agent.ConfigManager', return_value=mock_config_manager), \
             patch('desktop_tiny_agent.core.agent.PluginManager', return_value=mock_plugin_manager), \
             patch('desktop_tiny_agent.core.agent.TaskScheduler', return_value=mock_task_scheduler):
            return Agent()
    
    def test_init(self, agent):
        """测试初始化"""
        assert agent is not None
        assert not agent._running
        assert not agent._plugins_loaded
        assert agent._start_time is None
    
    def test_load_plugin_success(self, agent, mock_plugin_manager):
        """测试成功加载插件"""
        result = agent.load_plugin("test_plugin")
        assert result is True
        assert agent._plugins_loaded is True
        mock_plugin_manager.load_plugin.assert_called_once_with("test_plugin")
    
    def test_load_plugin_failure(self, agent, mock_plugin_manager):
        """测试插件加载失败"""
        mock_plugin_manager.load_plugin.return_value = False
        result = agent.load_plugin("test_plugin")
        assert result is False
        assert agent._plugins_loaded is False
    
    def test_load_plugin_exception(self, agent, mock_plugin_manager):
        """测试插件加载异常"""
        mock_plugin_manager.load_plugin.side_effect = Exception("Plugin error")
        result = agent.load_plugin("test_plugin")
        assert result is False
    
    def test_load_plugins_from_directory(self, agent, mock_plugin_manager):
        """测试从目录加载插件"""
        result = agent.load_plugins_from_directory("/test/plugins")
        assert result == ["test_plugin"]
        assert agent._plugins_loaded is True
        mock_plugin_manager.load_plugins_from_directory.assert_called_once_with("/test/plugins")
    
    def test_execute_task_success(self, agent, mock_task_scheduler):
        """测试成功执行任务"""
        result = agent.execute_task("test_task", param1="value1")
        assert result == {"result": "success"}
        mock_task_scheduler.execute_task.assert_called_once_with("test_task", param1="value1")
    
    def test_execute_task_exception(self, agent, mock_task_scheduler):
        """测试任务执行异常"""
        mock_task_scheduler.execute_task.side_effect = Exception("Task error")
        with pytest.raises(Exception):
            agent.execute_task("test_task")
    
    def test_schedule_task_success(self, agent, mock_task_scheduler):
        """测试成功调度任务"""
        result = agent.schedule_task("test_task", "*/5 * * * *")
        assert result is True
        mock_task_scheduler.schedule_task.assert_called_once_with("test_task", "*/5 * * * *")
    
    def test_schedule_task_failure(self, agent, mock_task_scheduler):
        """测试任务调度失败"""
        mock_task_scheduler.schedule_task.return_value = False
        result = agent.schedule_task("test_task", "*/5 * * * *")
        assert result is False
    
    def test_start_success(self, agent, mock_plugin_manager, mock_task_scheduler):
        """测试成功启动代理"""
        result = agent.start()
        assert result is True
        assert agent._running is True
        assert agent._start_time is not None
        mock_task_scheduler.start.assert_called_once()
        mock_plugin_manager.start.assert_called_once()
    
    def test_start_already_running(self, agent):
        """测试重复启动代理"""
        agent._running = True
        result = agent.start()
        assert result is True
    
    def test_start_failure(self, agent, mock_task_scheduler):
        """测试启动失败"""
        mock_task_scheduler.start.side_effect = Exception("Start error")
        result = agent.start()
        assert result is False
        assert not agent._running
    
    def test_stop_success(self, agent, mock_plugin_manager, mock_task_scheduler):
        """测试成功停止代理"""
        agent._running = True
        agent._start_time = 1234567890.0
        result = agent.stop()
        assert result is True
        assert not agent._running
        assert agent._start_time is None
        mock_task_scheduler.stop.assert_called_once()
        mock_plugin_manager.stop.assert_called_once()
    
    def test_stop_not_running(self, agent):
        """测试停止未运行的代理"""
        result = agent.stop()
        assert result is True
    
    def test_is_running(self, agent):
        """测试运行状态检查"""
        assert not agent.is_running()
        agent._running = True
        assert agent.is_running()
    
    def test_get_status(self, agent, mock_config_manager):
        """测试获取状态信息"""
        status = agent.get_status()
        assert status["running"] is False
        assert status["plugins_loaded"] == 0
        assert status["tasks_available"] == 0
        assert status["config_loaded"] is True
        assert status["uptime"] == 0
        assert status["start_time"] is None
    
    def test_get_uptime(self, agent):
        """测试获取运行时间"""
        assert agent.get_uptime() == 0.0
        agent._running = True
        agent._start_time = 1234567890.0
        uptime = agent.get_uptime()
        assert uptime > 0
    
    def test_reload_config(self, agent, mock_config_manager):
        """测试重载配置"""
        mock_config_manager.reload_config.return_value = True
        result = agent.reload_config()
        assert result is True
        mock_config_manager.reload_config.assert_called_once()
    
    def test_reload_plugins(self, agent, mock_plugin_manager):
        """测试重载插件"""
        result = agent.reload_plugins()
        assert result is True
        mock_plugin_manager.stop.assert_called_once()
        mock_plugin_manager.reload_plugins.assert_called_once()
        mock_plugin_manager.start.assert_called_once()
    
    def test_context_manager(self, agent):
        """测试上下文管理器"""
        with agent as a:
            assert a is agent
            assert a._running is True
        
        assert agent._running is False
    
    def test_destructor(self, agent):
        """测试析构函数"""
        agent._running = True
        agent.__del__()
        assert not agent._running


class TestAgentAsync:
    """Agent 异步方法测试"""
    
    @pytest.fixture
    def agent(self):
        """创建测试用的Agent实例"""
        with patch('desktop_tiny_agent.core.agent.ConfigManager'), \
             patch('desktop_tiny_agent.core.agent.PluginManager'), \
             patch('desktop_tiny_agent.core.agent.TaskScheduler'):
            return Agent()
    
    @pytest.mark.asyncio
    async def test_load_plugin_async(self, agent):
        """测试异步加载插件"""
        with patch.object(agent, 'load_plugin', return_value=True):
            result = await agent.load_plugin_async("test_plugin")
            assert result is True
    
    @pytest.mark.asyncio
    async def test_load_plugins_from_directory_async(self, agent):
        """测试异步从目录加载插件"""
        with patch.object(agent, 'load_plugins_from_directory', return_value=["plugin1"]):
            result = await agent.load_plugins_from_directory_async("/test/plugins")
            assert result == ["plugin1"]
    
    @pytest.mark.asyncio
    async def test_execute_task_async(self, agent):
        """测试异步执行任务"""
        with patch.object(agent, 'execute_task', return_value={"result": "success"}):
            result = await agent.execute_task_async("test_task")
            assert result == {"result": "success"}
    
    @pytest.mark.asyncio
    async def test_schedule_task_async(self, agent):
        """测试异步调度任务"""
        with patch.object(agent, 'schedule_task', return_value=True):
            result = await agent.schedule_task_async("test_task", "*/5 * * * *")
            assert result is True
    
    @pytest.mark.asyncio
    async def test_start_async(self, agent):
        """测试异步启动"""
        with patch.object(agent.task_scheduler, 'start_async'), \
             patch.object(agent.plugin_manager, 'start_async'):
            result = await agent.start_async()
            assert result is True
            assert agent._running is True
    
    @pytest.mark.asyncio
    async def test_stop_async(self, agent):
        """测试异步停止"""
        agent._running = True
        with patch.object(agent.task_scheduler, 'stop_async'), \
             patch.object(agent.plugin_manager, 'stop_async'):
            result = await agent.stop_async()
            assert result is True
            assert not agent._running
    
    @pytest.mark.asyncio
    async def test_async_context_manager(self, agent):
        """测试异步上下文管理器"""
        with patch.object(agent, 'start_async'), \
             patch.object(agent, 'stop_async'):
            async with agent as a:
                assert a is agent
            
            agent.start_async.assert_called_once()
            agent.stop_async.assert_called_once()


class TestAgentIntegration:
    """Agent 集成测试"""
    
    @pytest.fixture
    def temp_config_file(self, temp_dir):
        """创建临时配置文件"""
        config_file = temp_dir / "test_config.yaml"
        config_content = """
        agent:
          name: "Test Agent"
          version: "1.0.0"
          log_level: "INFO"
        
        plugins:
          system_monitor:
            enabled: true
            interval: 30
        
        tasks:
          default_timeout: 300
          max_concurrent: 5
        """
        config_file.write_text(config_content)
        return config_file
    
    def test_with_real_config(self, temp_config_file):
        """测试使用真实配置文件"""
        agent = Agent(str(temp_config_file))
        assert agent.config_manager is not None
        assert agent.plugin_manager is not None
        assert agent.task_scheduler is not None
    
    def test_plugin_loading_workflow(self, temp_dir):
        """测试插件加载工作流"""
        # 创建测试插件文件
        plugin_file = temp_dir / "test_plugin.py"
        plugin_content = '''
from desktop_tiny_agent import Plugin

class TestPlugin(Plugin):
    name = "test_plugin"
    version = "1.0.0"
    description = "Test plugin"
    author = "Test Author"
    
    def on_load(self):
        return True
    
    def on_unload(self):
        return True
    
    def execute(self, task_name, **kwargs):
        if task_name == "test_task":
            return {"result": "success"}
        return None
'''
        plugin_file.write_text(plugin_content)
        
        # 测试加载插件
        agent = Agent()
        result = agent.load_plugin(str(plugin_file))
        assert result is True
    
    def test_task_execution_workflow(self, temp_dir):
        """测试任务执行工作流"""
        # 创建测试插件
        plugin_file = temp_dir / "task_plugin.py"
        plugin_content = '''
from desktop_tiny_agent import Plugin

class TaskPlugin(Plugin):
    name = "task_plugin"
    version = "1.0.0"
    description = "Task execution plugin"
    author = "Test Author"
    
    def on_load(self):
        return True
    
    def on_unload(self):
        return True
    
    def execute(self, task_name, **kwargs):
        if task_name == "add":
            return kwargs.get("a", 0) + kwargs.get("b", 0)
        return None
'''
        plugin_file.write_text(plugin_content)
        
        # 测试任务执行
        agent = Agent()
        agent.load_plugin(str(plugin_file))
        result = agent.execute_task("add", a=5, b=3)
        assert result == 8


if __name__ == "__main__":
    pytest.main([__file__])
