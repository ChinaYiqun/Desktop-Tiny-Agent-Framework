# Desktop Tiny Agent 项目结构

本文档描述了 Desktop Tiny Agent 框架的完整项目结构，帮助你理解代码组织和各个组件的作用。

## 📁 项目根目录

```
desktop-tiny-agent/
├── README.md                    # 项目主要说明文档
├── LICENSE                      # MIT许可证
├── pyproject.toml              # 项目配置和依赖管理
├── src/                        # 源代码目录
│   └── desktop_tiny_agent/     # 主包目录
├── plugins/                    # 示例插件目录
├── config/                     # 配置文件目录
├── docs/                       # 文档目录
├── tests/                      # 测试代码目录
└── examples/                   # 示例代码目录
```

## 🔧 源代码结构

### 主包 (`src/desktop_tiny_agent/`)

```
desktop_tiny_agent/
├── __init__.py                 # 包初始化文件
├── cli.py                      # 命令行接口
├── core/                       # 核心组件
│   ├── __init__.py
│   ├── agent.py               # 核心代理类
│   ├── plugin.py              # 插件系统
│   ├── task.py                # 任务系统
│   └── config.py              # 配置管理
└── utils/                      # 工具模块
    ├── __init__.py
    └── logger.py              # 日志系统
```

### 核心组件详解

#### 1. 代理系统 (`core/agent.py`)

- **Agent**: 主要的代理类，协调所有组件
- 提供插件管理、任务执行、状态监控等功能
- 支持上下文管理器模式（with语句）

#### 2. 插件系统 (`core/plugin.py`)

- **Plugin**: 插件基类，所有插件必须继承此类
- **PluginManager**: 插件管理器，负责插件的加载、管理和生命周期控制
- 支持动态加载、热插拔、配置管理

#### 3. 任务系统 (`core/task.py`)

- **Task**: 任务定义类，包含任务的所有元数据
- **TaskExecutor**: 任务执行器，管理任务队列和工作线程
- **TaskScheduler**: 任务调度器，支持定时任务和调度表达式

#### 4. 配置管理 (`core/config.py`)

- **ConfigManager**: 配置管理器，支持多种格式和配置验证
- **AgentConfig**: 配置模型，使用Pydantic进行验证
- 支持YAML、JSON格式，支持配置合并和重载

#### 5. 日志系统 (`utils/logger.py`)

- **Logger**: 统一的日志管理接口
- 支持多种日志级别、文件轮转、格式化
- 自动创建日志目录和文件

### 命令行接口 (`cli.py`)

提供完整的命令行工具，包括：

- `init`: 初始化配置文件
- `start`: 启动代理
- `status`: 查看代理状态
- `load-plugin`: 加载插件
- `execute`: 执行任务
- `list-plugins`: 列出插件
- `list-tasks`: 列出任务
- `config`: 显示配置

## 🔌 插件系统

### 插件目录 (`plugins/`)

```
plugins/
├── system_monitor.py           # 系统监控插件
└── file_manager.py             # 文件管理插件
```

### 插件开发规范

每个插件必须：

1. 继承 `Plugin` 基类
2. 实现 `on_load()` 和 `on_unload()` 方法
3. 定义插件元数据（名称、版本、描述等）
4. 实现 `execute()` 方法处理任务
5. 提供 `get_tasks()` 方法描述可用任务

### 插件加载机制

- 支持从Python模块导入
- 支持从插件目录加载
- 自动发现和注册插件类
- 支持插件依赖管理

## ⚙️ 配置系统

### 配置文件目录 (`config/`)

```
config/
└── agent_config.yaml           # 示例配置文件
```

### 配置特性

- 支持YAML和JSON格式
- 配置验证和类型检查
- 默认配置和用户配置合并
- 配置热重载支持
- 嵌套配置支持

## 📚 文档系统

### 文档目录 (`docs/`)

```
docs/
├── user-guide.md               # 用户指南
├── developer-guide.md          # 开发者指南
├── plugin-development.md       # 插件开发指南
├── api-reference.md            # API参考
└── project-structure.md        # 项目结构说明
```

## 🧪 测试系统

### 测试目录 (`tests/`)

```
tests/
├── __init__.py
├── test_agent.py               # 代理测试
├── test_plugin.py              # 插件系统测试
├── test_task.py                # 任务系统测试
├── test_config.py              # 配置管理测试
└── test_logger.py              # 日志系统测试
```

## 📖 示例代码

### 示例目录 (`examples/`)

```
examples/
├── basic_usage.py              # 基本使用示例
├── plugin_example.py           # 插件开发示例
├── task_scheduling.py          # 任务调度示例
└── configuration.py             # 配置管理示例
```

## 🚀 构建和部署

### 项目配置 (`pyproject.toml`)

- 使用现代Python打包标准
- 支持开发依赖和文档依赖
- 配置代码格式化和类型检查
- 定义命令行入口点

### 依赖管理

核心依赖：
- `click`: 命令行界面
- `pydantic`: 数据验证
- `rich`: 富文本输出
- `watchdog`: 文件监控
- `psutil`: 系统信息
- `pyyaml`: YAML支持

开发依赖：
- `pytest`: 测试框架
- `black`: 代码格式化
- `isort`: 导入排序
- `flake8`: 代码检查
- `mypy`: 类型检查

## 🔄 开发工作流

### 代码质量

- 使用Black进行代码格式化
- 使用isort排序导入
- 使用flake8进行代码检查
- 使用mypy进行类型检查
- 使用pytest进行测试

### 版本控制

- 遵循语义化版本控制
- 使用Git进行版本管理
- 支持分支开发和合并请求

### 发布流程

1. 更新版本号
2. 运行测试套件
3. 构建分发包
4. 发布到PyPI
5. 创建Git标签

## 🌟 扩展性设计

### 架构特点

- **模块化设计**: 每个组件都是独立的模块
- **插件化架构**: 支持动态加载和卸载插件
- **配置驱动**: 通过配置文件控制行为
- **异步支持**: 支持异步任务执行
- **跨平台**: 支持Windows、macOS、Linux

### 扩展点

- 插件系统：开发自定义插件
- 任务系统：添加新的任务类型
- 配置系统：扩展配置选项
- 日志系统：自定义日志处理器
- 命令行：添加新的命令

## 📈 性能考虑

### 优化策略

- 懒加载：插件按需加载
- 连接池：复用资源连接
- 缓存：缓存常用数据
- 异步处理：非阻塞操作
- 资源管理：自动清理资源

### 监控指标

- 插件加载时间
- 任务执行时间
- 内存使用情况
- 响应延迟
- 错误率

这个项目结构设计遵循了Python最佳实践，提供了清晰的模块分离和扩展性，使得框架既易于使用又便于维护和扩展。
