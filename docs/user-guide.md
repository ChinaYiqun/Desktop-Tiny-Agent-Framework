# Desktop Tiny Agent 用户指南

欢迎使用 Desktop Tiny Agent！这是一个轻量级、模块化的桌面智能代理框架，专为快速构建桌面自动化应用而设计。

## 📋 目录

- [快速开始](#快速开始)
- [基本概念](#基本概念)
- [配置管理](#配置管理)
- [插件使用](#插件使用)
- [任务执行](#任务执行)
- [命令行工具](#命令行工具)
- [常见问题](#常见问题)

## 🚀 快速开始

### 安装

```bash
pip install desktop-tiny-agent
```

### 第一个代理

```python
from desktop_tiny_agent import Agent

# 创建代理实例
agent = Agent()

# 启动代理
agent.start()

# 执行任务
result = agent.execute_task("get_system_info")

# 停止代理
agent.stop()
```

## 🧠 基本概念

### 代理 (Agent)

代理是框架的核心组件，负责协调插件、任务调度和配置管理。每个代理实例都是独立的，可以同时运行多个代理。

### 插件 (Plugin)

插件是框架的功能扩展单元，每个插件提供特定的功能。框架内置了系统监控、文件管理等插件，你也可以开发自己的插件。

### 任务 (Task)

任务是插件提供的具体功能，比如获取系统信息、复制文件等。任务可以立即执行，也可以调度执行。

### 配置 (Configuration)

配置管理支持多种格式（YAML、JSON），可以设置代理行为、插件参数等。

## ⚙️ 配置管理

### 配置文件格式

框架支持 YAML 和 JSON 两种配置文件格式，推荐使用 YAML 格式。

### 创建配置文件

```bash
desktop-tiny-agent init --name "My Agent" --output config.yaml
```

### 配置文件结构

```yaml
# 基本配置
name: "My Desktop Agent"
version: "0.1.0"

# 日志配置
logging:
  level: "INFO"
  file: "logs/agent.log"

# 插件配置
plugins:
  system_monitor:
    monitor_interval: 10
    alert_thresholds:
      cpu_percent: 80
      memory_percent: 85

# 任务配置
tasks:
  max_workers: 4
  default_timeout: 300
```

### 加载配置文件

```python
from desktop_tiny_agent import Agent

# 使用配置文件创建代理
agent = Agent("config.yaml")
```

## 🔌 插件使用

### 内置插件

框架内置了以下插件：

- **系统监控插件**: 监控CPU、内存、磁盘、网络使用情况
- **文件管理插件**: 提供文件操作功能

### 加载插件

```python
# 加载单个插件
agent.load_plugin("system_monitor")

# 从目录加载所有插件
agent.load_plugins_from_directory("plugins/")
```

### 插件任务

每个插件都提供多个任务，可以通过以下方式查看：

```python
# 查看插件信息
plugin_info = agent.get_plugin_info("system_monitor")
print(plugin_info['tasks'])

# 列出所有插件
plugins = agent.list_plugins()
```

### 执行插件任务

```python
# 获取系统信息
system_info = agent.execute_task("get_system_info")

# 获取CPU信息
cpu_info = agent.execute_task("get_cpu_info")

# 搜索文件
search_result = agent.execute_task("search_files", 
                                 path="/home/user", 
                                 pattern="*.txt")
```

## 🎯 任务执行

### 任务类型

- **同步任务**: 立即执行并返回结果
- **异步任务**: 在后台执行
- **调度任务**: 按时间计划执行

### 执行任务

```python
# 立即执行
result = agent.execute_task("task_name", param1="value1")

# 调度执行
agent.schedule_task("task_name", "5m", param1="value1")
```

### 调度表达式

框架支持简单的调度表达式：

- `"30s"` - 30秒后执行
- `"5m"` - 5分钟后执行
- `"2h"` - 2小时后执行
- `"1d"` - 1天后执行

## 💻 命令行工具

### 基本命令

```bash
# 查看帮助
desktop-tiny-agent --help

# 初始化配置
desktop-tiny-agent init

# 启动代理
desktop-tiny-agent start

# 查看状态
desktop-tiny-agent status

# 列出插件
desktop-tiny-agent list-plugins

# 列出任务
desktop-tiny-agent list-tasks
```

### 启动代理

```bash
# 使用默认配置启动
desktop-tiny-agent start

# 使用指定配置文件启动
desktop-tiny-agent start --config config.yaml

# 加载指定插件目录
desktop-tiny-agent start --plugin-dir plugins/

# 以守护进程模式运行
desktop-tiny-agent start --daemon
```

### 执行任务

```bash
# 执行任务
desktop-tiny-agent execute "get_system_info"

# 执行带参数的任务
desktop-tiny-agent execute "search_files" --params '{"path": "/home", "pattern": "*.txt"}'
```

## 🔧 常见问题

### Q: 如何开发自定义插件？

A: 继承 `Plugin` 基类，实现必要的方法，然后放到插件目录中即可。

```python
from desktop_tiny_agent import Plugin

class MyPlugin(Plugin):
    name = "my_plugin"
    version = "1.0.0"
    
    def on_load(self):
        return True
    
    def on_unload(self):
        return True
    
    def execute(self, task_name, **kwargs):
        if task_name == "my_task":
            return "Hello World!"
```

### Q: 如何配置日志？

A: 在配置文件中设置日志选项：

```yaml
logging:
  level: "DEBUG"
  file: "logs/agent.log"
  max_size: "10MB"
  backup_count: 5
```

### Q: 如何监控系统资源？

A: 使用系统监控插件：

```python
# 加载插件
agent.load_plugin("system_monitor")

# 获取系统信息
system_info = agent.execute_task("get_system_info")
cpu_info = agent.execute_task("get_cpu_info")
memory_info = agent.execute_task("get_memory_info")

# 开始监控
agent.execute_task("start_monitoring", interval=10)
```

### Q: 如何管理文件？

A: 使用文件管理插件：

```python
# 加载插件
agent.load_plugin("file_manager")

# 列出目录
files = agent.execute_task("list_directory", path="/home/user")

# 搜索文件
results = agent.execute_task("search_files", 
                           path="/home/user", 
                           pattern="*.py")

# 复制文件
agent.execute_task("copy_file", 
                  source="/home/user/file.txt", 
                  destination="/backup/")
```

### Q: 如何设置任务超时？

A: 在配置文件中设置默认超时，或在执行时指定：

```yaml
tasks:
  default_timeout: 300  # 5分钟
```

```python
# 执行时指定超时
result = agent.execute_task("long_running_task", timeout=600)
```

## 📚 更多资源

- [开发者文档](developer-guide.md)
- [插件开发指南](plugin-development.md)
- [API参考](api-reference.md)
- [示例代码](examples/)

## 🤝 获取帮助

如果你在使用过程中遇到问题：

1. 查看本文档的常见问题部分
2. 检查日志文件获取详细错误信息
3. 在项目仓库提交 Issue
4. 参与社区讨论

祝你使用愉快！🚀
