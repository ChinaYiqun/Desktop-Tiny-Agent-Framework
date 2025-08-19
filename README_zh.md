# Desktop Tiny Agent

[![PyPI 版本](https://badge.fury.io/py/desktop-tiny-agent.svg)](https://badge.fury.io/py/desktop-tiny-agent)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![许可证: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![构建状态](https://badge.fury.io/py/desktop-tiny-agent.svg)](https://badge.fury.io/py/desktop-tiny-agent)
[![代码覆盖率](https://img.shields.io/badge/coverage-80%25-green.svg)](https://badge.fury.io/py/desktop-tiny-agent)

一个轻量级、模块化的桌面智能代理框架，专为快速构建桌面自动化应用而设计。

## 🚀 特性

- **轻量级**: 核心引擎仅需几MB，启动快速
- **模块化**: 插件化架构，按需加载功能
- **跨平台**: 支持 Windows、macOS 和 Linux
- **易扩展**: 简单的API设计，快速开发插件
- **配置灵活**: 支持多种配置方式
- **实时监控**: 内置任务执行监控和日志系统
- **CLI支持**: 提供完整的命令行界面
- **异步支持**: 支持同步和异步操作模式

## 💡 项目用途

Desktop Tiny Agent 是一个强大的桌面自动化框架，可以帮助你：

### 🖥️ 系统监控与管理
- **实时监控**: 监控CPU、内存、磁盘使用率，及时发现系统问题
- **进程管理**: 查看和管理运行中的进程，优化系统性能
- **资源统计**: 生成系统资源使用报告，帮助性能调优
- **自动化维护**: 定时清理临时文件，释放磁盘空间

### 📁 文件管理自动化
- **智能整理**: 按文件类型自动分类整理文档、图片、视频等
- **批量操作**: 批量重命名、移动、复制文件，提高工作效率
- **文件监控**: 监控指定目录变化，自动备份重要文件
- **重复检测**: 识别并处理重复文件，节省存储空间

### 🔄 任务调度与自动化
- **定时任务**: 设置定时执行系统维护、数据备份等任务
- **条件触发**: 基于系统状态或文件变化自动执行相应操作
- **任务链**: 将多个任务组合成工作流，实现复杂自动化
- **失败重试**: 智能重试机制，确保任务可靠执行

### 🛠️ 开发与运维工具
- **开发助手**: 自动化代码格式化、测试运行、构建部署
- **环境管理**: 自动配置开发环境，管理依赖包
- **日志分析**: 收集分析应用日志，快速定位问题
- **性能测试**: 自动化性能测试，持续监控应用性能

### 🏠 个人生活助手
- **桌面整理**: 自动整理桌面图标，保持工作环境整洁
- **媒体管理**: 自动下载、分类、整理音乐、视频、图片
- **提醒通知**: 定时提醒重要事项，管理个人日程
- **数据同步**: 自动同步重要文件到云端，防止数据丢失

## 📋 具体应用场景

### 场景1: 开发者的自动化工作流
```python
# 自动代码质量检查
agent.schedule_task("run_tests", "daily")
agent.schedule_task("format_code", "on_save")
agent.schedule_task("update_dependencies", "weekly")
```

### 场景2: 系统管理员的监控工具
```python
# 实时系统监控
agent.execute_task("start_monitoring", interval=30)
agent.schedule_task("cleanup_temp_files", "daily")
agent.schedule_task("backup_important_data", "weekly")
```

### 场景3: 内容创作者的媒体管理
```python
# 自动媒体文件整理
agent.execute_task("organize_files", source="~/Downloads", target="~/Media")
agent.schedule_task("backup_media", "daily")
agent.execute_task("remove_duplicates", path="~/Pictures")
```

### 场景4: 办公人员的文档自动化
```python
# 文档自动备份和整理
agent.schedule_task("backup_documents", "hourly")
agent.execute_task("organize_files", source="~/Documents")
agent.schedule_task("cleanup_recycle_bin", "weekly")
```

## 📋 系统要求

- **Python**: 3.8 或更高版本
- **操作系统**: Windows 10+, macOS 10.14+, Ubuntu 18.04+
- **内存**: 最低 128MB RAM
- **磁盘空间**: 最低 50MB 可用空间

## 🏗️ 架构

```
Desktop Tiny Agent
├── Core Engine (核心引擎)
├── Plugin System (插件系统)
├── Task Scheduler (任务调度器)
├── Configuration Manager (配置管理)
├── API Gateway (API网关)
└── Plugin Store (插件商店)
```

## 📁 项目结构

```
project-new/
├── config/                 # 配置文件目录
│   └── agent_config.yaml  # 代理配置文件
├── docs/                  # 文档目录
│   ├── project-structure.md
│   └── user-guide.md
├── examples/              # 示例代码
│   └── basic_usage.py    # 基本使用示例
├── plugins/               # 内置插件
│   ├── file_manager.py   # 文件管理插件
│   └── system_monitor.py # 系统监控插件
├── src/                   # 源代码
│   └── desktop_tiny_agent/
│       ├── core/         # 核心模块
│       ├── utils/        # 工具模块
│       └── cli.py       # 命令行接口
├── tests/                 # 测试代码
├── pyproject.toml        # 项目配置
└── README.md
```

## 📦 快速开始

### 安装

#### 从 PyPI 安装（推荐）

```bash
pip install desktop-tiny-agent
```

#### 从源码安装

```bash
git clone https://github.com/desktop-tiny-agent/desktop-tiny-agent.git
cd desktop-tiny-agent
pip install -e .
```

#### 开发环境安装

```bash
git clone https://github.com/desktop-tiny-agent/desktop-tiny-agent.git
cd desktop-tiny-agent
pip install -e ".[dev]"
```

### 基本使用

#### Python API 使用

```python
from desktop_tiny_agent import Agent

# 创建代理实例
agent = Agent()

# 注册插件
agent.load_plugin("file_manager")
agent.load_plugin("system_monitor")

# 执行任务
agent.execute_task("monitor_system")

# 更多实用示例
# 1. 系统监控
system_info = agent.execute_task("get_system_info")
cpu_usage = agent.execute_task("get_cpu_info")
memory_info = agent.execute_task("get_memory_info")

# 2. 文件管理
agent.execute_task("organize_files", source="~/Downloads", target="~/Organized")
agent.execute_task("backup_file", source="~/Documents", target="~/Backup")

# 3. 任务调度
agent.schedule_task("cleanup_temp_files", "daily")
agent.schedule_task("backup_important_data", "weekly")
agent.schedule_task("check_system_health", "2h")
```

#### 命令行使用

```bash
# 查看帮助
desktop-tiny-agent --help

# 启动代理
desktop-tiny-agent start

# 列出可用插件
desktop-tiny-agent plugins list

# 执行任务
desktop-tiny-agent task execute get_system_info

# 查看代理状态
desktop-tiny-agent status

# 更多实用命令
# 系统监控
desktop-tiny-agent task execute get_cpu_info
desktop-tiny-agent task execute get_memory_info
desktop-tiny-agent task execute start_monitoring --interval 30

# 文件管理
desktop-tiny-agent task execute list_directory --path ~/Documents
desktop-tiny-agent task execute organize_files --source ~/Downloads --target ~/Organized
desktop-tiny-agent task execute backup_file --source ~/Pictures --target ~/Backup

# 任务调度
desktop-tiny-agent task schedule cleanup_temp_files --interval daily
desktop-tiny-agent task schedule backup_data --interval weekly
desktop-tiny-agent task schedule health_check --interval 2h

# 查看任务状态
desktop-tiny-agent task list
desktop-tiny-agent task status cleanup_temp_files
```

## ⚙️ 配置

### 配置文件位置

- **全局配置**: `~/.config/desktop-tiny-agent/config.yaml`
- **项目配置**: `./config/agent_config.yaml`
- **环境变量**: 支持通过环境变量覆盖配置

### 配置示例

```yaml
# config/agent_config.yaml
agent:
  name: "我的桌面代理"
  version: "1.0.0"
  log_level: "INFO"
  plugins_dir: "./plugins"
  
plugins:
  system_monitor:
    enabled: true
    interval: 30
    metrics: ["cpu", "memory", "disk", "network"]
    alert_thresholds:
      cpu_usage: 80
      memory_usage: 85
      disk_usage: 90
  
  file_manager:
    enabled: true
    watch_dirs: ["~/Documents", "~/Downloads", "~/Pictures"]
    auto_backup: true
    backup_schedule: "daily"
    organize_rules:
      documents: ["*.pdf", "*.doc", "*.docx", "*.txt"]
      images: ["*.jpg", "*.png", "*.gif"]
      videos: ["*.mp4", "*.avi", "*.mov"]
    
  # 自定义插件配置
  custom_plugin:
    enabled: true
    api_key: "${CUSTOM_API_KEY}"
    webhook_url: "https://webhook.site/your-endpoint"

tasks:
  default_timeout: 300
  max_concurrent: 5
  retry_count: 3
  
  # 预定义任务
  scheduled_tasks:
    daily_cleanup:
      task: "cleanup_temp_files"
      schedule: "0 2 * * *"  # 每天凌晨2点
      enabled: true
    
    weekly_backup:
      task: "backup_important_data"
      schedule: "0 3 * * 0"  # 每周日凌晨3点
      enabled: true
    
    health_check:
      task: "check_system_health"
      schedule: "*/30 * * * *"  # 每30分钟
      enabled: true

notifications:
  enabled: true
  channels: ["desktop", "email", "webhook"]
  email:
    smtp_server: "smtp.gmail.com"
    smtp_port: 587
    username: "${EMAIL_USERNAME}"
    password: "${EMAIL_PASSWORD}"
```

## 🔌 插件开发

### 基本插件结构

```python
from desktop_tiny_agent import Plugin

class MyPlugin(Plugin):
    name = "my_plugin"
    version = "1.0.0"
    description = "我的自定义插件"
    author = "Your Name"
    
    def on_load(self):
        """插件加载时调用"""
        print("插件已加载")
    
    def on_unload(self):
        """插件卸载时调用"""
        print("插件已卸载")
    
    def execute(self, task_name, **kwargs):
        """执行任务"""
        if task_name == "my_task":
            return self.do_something()
        return {"error": "未知任务"}
    
    def do_something(self):
        return {"result": "任务执行完成"}
```

### 插件生命周期

1. **加载阶段**: `on_load()` 方法被调用
2. **运行阶段**: 插件正常执行任务
3. **卸载阶段**: `on_unload()` 方法被调用

### 插件发布

```bash
# 构建插件包
python setup.py sdist bdist_wheel

# 发布到 PyPI
twine upload dist/*
```

## 🧪 测试和开发

### 运行测试

```bash
# 运行所有测试
pytest

# 运行测试并生成覆盖率报告
pytest --cov=desktop_tiny_agent --cov-report=html

# 运行特定测试文件
pytest tests/test_agent.py
```

### 代码质量检查

```bash
# 代码格式化
black src/ tests/
isort src/ tests/

# 代码检查
flake8 src/ tests/
mypy src/

# 运行所有检查
pre-commit run --all-files
```

### 开发工具

- **pytest**: 测试框架
- **black**: 代码格式化
- **isort**: 导入排序
- **flake8**: 代码风格检查
- **mypy**: 类型检查
- **pre-commit**: Git 钩子管理

## 📚 文档

- [用户指南](docs/user-guide.md) - 详细的使用说明
- [项目结构](docs/project-structure.md) - 项目架构说明
- [插件开发指南](docs/plugin-development.md) - 插件开发教程
- [API参考](docs/api-reference.md) - 完整的API文档
- [配置说明](docs/configuration.md) - 配置选项详解

## 🚨 故障排除

### 常见问题

#### 1. 插件加载失败

```bash
# 检查插件目录权限
ls -la plugins/

# 查看详细错误日志
desktop-tiny-agent --log-level DEBUG
```

#### 2. 任务执行超时

```yaml
# 在配置文件中增加超时时间
tasks:
  default_timeout: 600  # 10分钟
```

#### 3. 内存使用过高

```yaml
# 限制并发任务数
tasks:
  max_concurrent: 3
```

### 获取帮助

- **GitHub Issues**: [报告问题](https://github.com/desktop-tiny-agent/desktop-tiny-agent/issues)
- **Discussions**: [社区讨论](https://github.com/desktop-tiny-agent/desktop-tiny-agent/discussions)
- **Wiki**: [使用技巧](https://github.com/desktop-tiny-agent/desktop-tiny-agent/wiki)

## 📈 性能优化

### 推荐配置

```yaml
agent:
  log_level: "WARNING"  # 生产环境使用WARNING级别
  
plugins:
  system_monitor:
    interval: 60  # 增加监控间隔
    
tasks:
  max_concurrent: 3  # 限制并发数
  default_timeout: 300  # 设置合理超时
```

### 监控指标

- CPU 使用率
- 内存占用
- 任务执行时间
- 插件响应时间

## 🔄 更新日志

### v0.1.0 (当前版本)

- ✨ 初始版本发布
- 🔌 基础插件系统
- 📋 任务调度功能
- ⚙️ 配置管理
- 🖥️ CLI 界面

### 即将推出

- 🌐 Web 管理界面
- 📊 可视化监控面板
- 🔐 权限管理系统
- 📱 移动端支持

## 🤝 贡献

我们欢迎所有形式的贡献！

### 贡献方式

1. **报告 Bug**: 在 [GitHub Issues](https://github.com/desktop-tiny-agent/desktop-tiny-agent/issues) 中报告问题
2. **功能建议**: 在 [Discussions](https://github.com/desktop-tiny-agent/desktop-tiny-agent/discussions) 中提出建议
3. **代码贡献**: Fork 项目并提交 Pull Request
4. **文档改进**: 帮助完善文档和示例
5. **社区支持**: 回答其他用户的问题

### 开发流程

1. Fork 项目仓库
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

### 代码规范

- 遵循 PEP 8 代码风格
- 添加适当的类型注解
- 编写测试用例
- 更新相关文档

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

## 🌟 致谢

感谢所有为这个项目做出贡献的开发者！

### 核心贡献者

- [Desktop Tiny Agent Team](https://github.com/desktop-tiny-agent) - 核心开发团队

### 开源依赖

- [Click](https://github.com/pallets/click) - 命令行界面库
- [Pydantic](https://github.com/pydantic/pydantic) - 数据验证库
- [Rich](https://github.com/Textualize/rich) - 终端美化库
- [Watchdog](https://github.com/gorakhargosh/watchdog) - 文件监控库

## 📞 联系我们

- **项目主页**: [https://github.com/desktop-tiny-agent/desktop-tiny-agent](https://github.com/desktop-tiny-agent/desktop-tiny-agent)
- **文档**: [https://desktop-tiny-agent.readthedocs.io/](https://desktop-tiny-agent.readthedocs.io/)
- **问题反馈**: [GitHub Issues](https://github.com/desktop-tiny-agent/desktop-tiny-agent/issues)
- **社区讨论**: [GitHub Discussions](https://github.com/desktop-tiny-agent/desktop-tiny-agent/discussions)
- **邮箱**: team@desktop-tiny-agent.com

---

⭐ 如果这个项目对你有帮助，请给我们一个星标！
