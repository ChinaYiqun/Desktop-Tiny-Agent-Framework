# Desktop Tiny Agent 配置说明

本文档详细说明了 Desktop Tiny Agent 的配置文件结构和配置方法。

## 配置文件概览

项目包含以下配置文件：

- `agent_config.yaml` - 基础配置文件
- `advanced_config.yaml` - 高级功能配置文件
- `env_template.txt` - 环境变量模板
- `validate_config.py` - 配置验证脚本

## 1. agent_config.yaml - 基础配置

这是主要的配置文件，包含代理的基本设置。

### 基本配置
```yaml
name: "My Desktop Agent"  # 代理名称
version: "2.0.0"          # 代理版本
```

### 日志配置
```yaml
logging:
  level: "INFO"           # 日志级别
  file: "logs/agent.log"  # 日志文件路径
  max_size: "10MB"        # 日志文件最大大小
  backup_count: 5         # 保留的日志文件数量
```

### 插件配置
```yaml
plugins:
  system_monitor:
    enabled: true         # 是否启用插件
    monitor_interval: 10  # 监控间隔（秒）
    alert_thresholds:     # 告警阈值
      cpu_percent: 80
      memory_percent: 85
      disk_percent: 90
```

### 任务配置
```yaml
tasks:
  max_workers: 4          # 最大工作线程数
  default_timeout: 300    # 默认任务超时时间（秒）
  max_retries: 3          # 最大重试次数
  max_concurrent: 10      # 最大并发任务数
```

### 系统配置
```yaml
system:
  auto_start: false       # 是否自动启动
  check_updates: true     # 是否检查更新
  plugin_auto_reload: false # 是否自动重新加载插件
  data_dir: "data"        # 数据目录
  temp_dir: "temp"        # 临时文件目录
```

### 安全配置
```yaml
security:
  allowed_plugins: []     # 允许加载的插件列表
  blocked_plugins: []     # 阻止加载的插件列表
  require_authentication: false # 是否需要身份验证
  jwt_secret: "${JWT_SECRET}"  # JWT密钥
  jwt_expiry: 3600       # JWT过期时间（秒）
```

### Web界面配置
```yaml
web:
  enabled: true           # 是否启用Web界面
  host: "127.0.0.1"      # Web服务监听地址
  port: 5000             # Web服务端口
  debug: false           # 调试模式
```

## 2. advanced_config.yaml - 高级功能配置

这个文件包含高级功能的配置，如AI增强、分布式执行等。

### AI增强功能
```yaml
agent:
  ai:
    enabled: true
    openai_api_key: "${OPENAI_API_KEY}"
    model_name: "gpt-4"
    max_tokens: 1000
    temperature: 0.3
```

### 高级任务调度器
```yaml
scheduler:
  max_workers: 8
  max_concurrent_tasks: 20
  enable_resource_optimization: true
  enable_ai_optimization: true
```

### Web管理界面
```yaml
web:
  enabled: true
  host: "127.0.0.1"
  port: 5000
  secret_key: "${WEB_SECRET_KEY}"
  debug: false
```

### 插件市场
```yaml
marketplace:
  enabled: true
  url: "https://api.desktop-tiny-agent.com"
  local_repository: "~/.desktop-tiny-agent/plugins"
```

### 监控和指标
```yaml
monitoring:
  enabled: true
  prometheus:
    enabled: true
    port: 9090
  grafana:
    enabled: true
    url: "http://localhost:3000"
```

### 消息队列
```yaml
message_queue:
  enabled: true
  redis:
    host: "localhost"
    port: 6379
    password: "${REDIS_PASSWORD}"
```

### 分布式执行
```yaml
distributed:
  enabled: false
  nodes:
    - name: "node-1"
      host: "192.168.1.100"
      port: 5001
```

### 插件配置
```yaml
plugins:
  file_manager:
    enabled: true
    watch_dirs: ["~/Documents", "~/Downloads", "~/Desktop"]
    auto_backup: true
    backup_retention_days: 30
```

### 通知配置
```yaml
notifications:
  enabled: true
  channels:
    web:
      enabled: true
    email:
      enabled: false
      smtp_server: "smtp.gmail.com"
    slack:
      enabled: false
      webhook_url: "${SLACK_WEBHOOK_URL}"
```

### 安全配置
```yaml
security:
  authentication:
    enabled: true
    method: "jwt"
    jwt_secret: "${JWT_SECRET}"
    jwt_expiry: 3600
```

### 备份和恢复
```yaml
backup:
  enabled: true
  auto_backup:
    enabled: true
    interval: 86400  # 24小时
    retention_count: 7
```

## 3. 环境变量配置

复制 `env_template.txt` 为 `.env` 文件，并填入实际值：

```bash
# 复制模板文件
cp env_template.txt .env

# 编辑 .env 文件，填入实际值
```

### 必需的环境变量
- `OPENAI_API_KEY` - OpenAI API 密钥
- `WEB_SECRET_KEY` - Web 服务密钥
- `JWT_SECRET` - JWT 签名密钥

### 可选的环境变量
- `REDIS_PASSWORD` - Redis 密码
- `GRAFANA_API_KEY` - Grafana API 密钥
- `EMAIL_USERNAME` - 邮件用户名
- `EMAIL_PASSWORD` - 邮件密码
- `SLACK_WEBHOOK_URL` - Slack Webhook URL
- `TELEGRAM_BOT_TOKEN` - Telegram 机器人令牌
- `AWS_ACCESS_KEY` - AWS 访问密钥
- `AWS_SECRET_KEY` - AWS 秘密密钥

## 4. 配置验证

使用配置验证脚本检查配置文件的正确性：

```bash
cd config
python validate_config.py
```

验证脚本会检查：
- YAML 语法正确性
- 配置结构完整性
- 环境变量设置情况
- 配置项的有效性

## 5. 配置最佳实践

### 安全性
1. 不要在配置文件中硬编码敏感信息
2. 使用环境变量存储密钥和密码
3. 定期轮换密钥和密码
4. 限制配置文件的访问权限

### 性能
1. 根据系统资源调整工作线程数
2. 合理设置监控间隔
3. 配置适当的日志级别
4. 启用资源优化功能

### 可维护性
1. 使用有意义的配置项名称
2. 添加详细的注释说明
3. 定期备份配置文件
4. 使用版本控制管理配置变更

### 监控
1. 启用系统监控插件
2. 配置适当的告警阈值
3. 设置通知渠道
4. 启用性能指标收集

## 6. 故障排除

### 常见问题

1. **配置文件语法错误**
   - 检查 YAML 语法
   - 使用验证脚本检查
   - 查看错误日志

2. **环境变量未设置**
   - 检查 `.env` 文件
   - 确认环境变量已加载
   - 使用验证脚本检查

3. **插件加载失败**
   - 检查插件配置
   - 确认插件文件存在
   - 查看插件日志

4. **Web服务启动失败**
   - 检查端口是否被占用
   - 确认密钥已设置
   - 查看服务日志

### 调试技巧

1. 启用调试模式
2. 增加日志级别
3. 使用配置验证脚本
4. 检查系统资源使用情况

## 7. 配置示例

### 开发环境配置
```yaml
# agent_config.yaml
logging:
  level: "DEBUG"
  file: null

system:
  debug: true
  plugin_auto_reload: true

web:
  debug: true
  host: "127.0.0.1"
```

### 生产环境配置
```yaml
# agent_config.yaml
logging:
  level: "WARNING"
  file: "logs/agent.log"

system:
  debug: false
  plugin_auto_reload: false

web:
  debug: false
  host: "0.0.0.0"
```

### 高可用配置
```yaml
# advanced_config.yaml
distributed:
  enabled: true
  nodes:
    - name: "primary"
      host: "192.168.1.100"
      port: 5001
    - name: "secondary"
      host: "192.168.1.101"
      port: 5001

backup:
  enabled: true
  storage:
    type: "s3"
    s3:
      bucket: "production-backups"
      region: "us-east-1"
```

## 8. 更新日志

### v2.0.0
- 添加 AI 增强功能配置
- 新增高级任务调度器
- 支持分布式执行
- 增强的安全配置
- 完善的监控和指标

### v1.0.0
- 基础配置结构
- 插件系统配置
- 任务管理配置
- 基本的 Web 界面

---

如有问题，请查看项目文档或提交 Issue。
