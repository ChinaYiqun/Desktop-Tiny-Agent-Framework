"""
命令行接口 - Desktop Tiny Agent 的命令行工具
"""

import asyncio
import click
import json
import sys
from pathlib import Path
from typing import Optional

from .core.agent import Agent
from .core.config import ConfigManager
from .utils.logger import Logger, configure_logging


@click.group()
@click.version_option(version="0.1.0", prog_name="Desktop Tiny Agent")
@click.option('--config', '-c', help='配置文件路径')
@click.option('--verbose', '-v', is_flag=True, help='详细输出')
@click.pass_context
def cli(ctx, config, verbose):
    """
    Desktop Tiny Agent - 轻量级桌面智能代理框架
    
    一个模块化、可扩展的桌面自动化框架，支持插件化架构。
    """
    # 确保上下文对象存在
    ctx.ensure_object(dict)
    
    # 设置详细模式
    if verbose:
        configure_logging({'level': 'DEBUG'})
    else:
        configure_logging({'level': 'INFO'})
    
    # 存储配置路径
    ctx.obj['config_path'] = config


@cli.command()
@click.option('--name', '-n', default='Desktop Tiny Agent', help='代理名称')
@click.option('--output', '-o', help='输出文件路径')
@click.pass_context
def init(ctx, name, output):
    """初始化新的代理配置"""
    try:
        config_manager = ConfigManager()
        
        # 设置代理名称
        config_manager.set('name', name)
        
        # 确定输出路径
        if output:
            output_path = Path(output)
        else:
            output_path = Path.cwd() / 'agent_config.yaml'
        
        # 保存配置
        if config_manager.save_config(output_path):
            click.echo(f"✅ 代理配置已创建: {output_path}")
            click.echo(f"📝 代理名称: {name}")
            click.echo("🚀 使用 'desktop-tiny-agent start' 启动代理")
        else:
            click.echo("❌ 创建配置文件失败", err=True)
            sys.exit(1)
            
    except Exception as e:
        click.echo(f"❌ 初始化失败: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--config', '-c', help='配置文件路径')
@click.option('--plugin-dir', '-p', help='插件目录路径')
@click.option('--daemon', '-d', is_flag=True, help='以守护进程模式运行')
@click.pass_context
def start(ctx, config, plugin_dir, daemon):
    """启动代理"""
    try:
        # 确定配置文件路径
        config_path = config or ctx.obj.get('config_path')
        
        # 创建代理实例
        agent = Agent(config_path)
        
        # 加载插件目录
        if plugin_dir:
            loaded_plugins = agent.load_plugins_from_directory(plugin_dir)
            if loaded_plugins:
                click.echo(f"📦 已加载插件: {', '.join(loaded_plugins)}")
        
        # 启动代理
        if agent.start():
            click.echo("✅ 代理启动成功")
            
            if daemon:
                click.echo("🔄 代理正在后台运行...")
                # 这里可以实现守护进程逻辑
                try:
                    # 简单的保持运行
                    while agent.is_running():
                        asyncio.sleep(1)
                except KeyboardInterrupt:
                    click.echo("\n🛑 收到停止信号")
            else:
                click.echo("🔄 代理正在运行... (按 Ctrl+C 停止)")
                try:
                    # 保持运行直到用户中断
                    while agent.is_running():
                        asyncio.sleep(1)
                except KeyboardInterrupt:
                    click.echo("\n🛑 收到停止信号")
        else:
            click.echo("❌ 代理启动失败", err=True)
            sys.exit(1)
            
    except Exception as e:
        click.echo(f"❌ 启动代理失败: {e}", err=True)
        sys.exit(1)
    finally:
        if 'agent' in locals():
            agent.stop()


@cli.command()
@click.option('--config', '-c', help='配置文件路径')
@click.pass_context
def status(ctx, config):
    """显示代理状态"""
    try:
        # 确定配置文件路径
        config_path = config or ctx.obj.get('config_path')
        
        # 创建代理实例
        agent = Agent(config_path)
        
        # 获取状态信息
        status_info = agent.get_status()
        
        click.echo("📊 Desktop Tiny Agent 状态")
        click.echo("=" * 40)
        click.echo(f"运行状态: {'🟢 运行中' if status_info['running'] else '🔴 已停止'}")
        click.echo(f"已加载插件: {status_info['plugins_loaded']}")
        click.echo(f"可用任务: {status_info['tasks_available']}")
        click.echo(f"配置已加载: {'✅ 是' if status_info['config_loaded'] else '❌ 否'}")
        
        if status_info['running']:
            uptime = status_info['uptime']
            hours = int(uptime // 3600)
            minutes = int((uptime % 3600) // 60)
            seconds = int(uptime % 60)
            click.echo(f"运行时长: {hours:02d}:{minutes:02d}:{seconds:02d}")
        
        # 显示插件信息
        plugins = agent.list_plugins()
        if plugins:
            click.echo("\n📦 已加载插件:")
            for plugin in plugins:
                click.echo(f"  • {plugin['name']} v{plugin['version']} - {plugin['description']}")
        
        # 显示任务信息
        tasks = agent.list_tasks()
        if tasks:
            click.echo("\n🎯 可用任务:")
            for task in tasks:
                click.echo(f"  • {task['name']}")
                
    except Exception as e:
        click.echo(f"❌ 获取状态失败: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('plugin_name')
@click.option('--config', '-c', help='配置文件路径')
@click.pass_context
def load_plugin(ctx, plugin_name, config):
    """加载指定插件"""
    try:
        # 确定配置文件路径
        config_path = config or ctx.obj.get('config_path')
        
        # 创建代理实例
        agent = Agent(config_path)
        
        # 加载插件
        if agent.load_plugin(plugin_name):
            click.echo(f"✅ 插件 {plugin_name} 加载成功")
            
            # 显示插件信息
            plugin_info = agent.get_plugin_info(plugin_name)
            if plugin_info:
                click.echo(f"📝 插件描述: {plugin_info['description']}")
                click.echo(f"👤 作者: {plugin_info['author']}")
                click.echo(f"📦 版本: {plugin_info['version']}")
        else:
            click.echo(f"❌ 插件 {plugin_name} 加载失败", err=True)
            sys.exit(1)
            
    except Exception as e:
        click.echo(f"❌ 加载插件失败: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('task_name')
@click.option('--config', '-c', help='配置文件路径')
@click.option('--params', '-p', help='任务参数 (JSON格式)')
@click.pass_context
def execute(ctx, task_name, config, params):
    """执行指定任务"""
    try:
        # 确定配置文件路径
        config_path = config or ctx.obj.get('config_path')
        
        # 解析任务参数
        task_params = {}
        if params:
            try:
                task_params = json.loads(params)
            except json.JSONDecodeError:
                click.echo("❌ 无效的JSON参数格式", err=True)
                sys.exit(1)
        
        # 创建代理实例
        agent = Agent(config_path)
        
        # 执行任务
        click.echo(f"🚀 执行任务: {task_name}")
        result = agent.execute_task(task_name, **task_params)
        
        click.echo(f"✅ 任务执行完成")
        if result is not None:
            click.echo(f"📊 执行结果: {result}")
            
    except Exception as e:
        click.echo(f"❌ 执行任务失败: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--config', '-c', help='配置文件路径')
@click.pass_context
def list_plugins(ctx, config):
    """列出所有可用插件"""
    try:
        # 确定配置文件路径
        config_path = config or ctx.obj.get('config_path')
        
        # 创建代理实例
        agent = Agent(config_path)
        
        # 获取插件列表
        plugins = agent.list_plugins()
        
        if plugins:
            click.echo(f"📦 找到 {len(plugins)} 个插件:")
            click.echo("=" * 60)
            
            for plugin in plugins:
                click.echo(f"🔌 {plugin['name']}")
                click.echo(f"   版本: {plugin['version']}")
                click.echo(f"   描述: {plugin['description']}")
                click.echo(f"   作者: {plugin['author']}")
                click.echo(f"   状态: {'✅ 已初始化' if plugin['initialized'] else '⏳ 未初始化'}")
                
                if plugin['tasks']:
                    click.echo(f"   任务: {', '.join([t['name'] for t in plugin['tasks']])}")
                
                click.echo()
        else:
            click.echo("📭 没有找到已加载的插件")
            
    except Exception as e:
        click.echo(f"❌ 列出插件失败: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--config', '-c', help='配置文件路径')
@click.pass_context
def list_tasks(ctx, config):
    """列出所有可用任务"""
    try:
        # 确定配置文件路径
        config_path = config or ctx.obj.get('config_path')
        
        # 创建代理实例
        agent = Agent(config_path)
        
        # 获取任务列表
        tasks = agent.list_tasks()
        
        if tasks:
            click.echo(f"🎯 找到 {len(tasks)} 个任务:")
            click.echo("=" * 60)
            
            for task in tasks:
                click.echo(f"📋 {task['name']}")
                click.echo(f"   优先级: {task['priority']}")
                click.echo(f"   超时: {task['timeout'] or '无限制'} 秒")
                click.echo(f"   最大重试: {task['max_retries']}")
                click.echo(f"   标签: {', '.join(task['tags']) if task['tags'] else '无'}")
                click.echo()
        else:
            click.echo("📭 没有找到可用的任务")
            
    except Exception as e:
        click.echo(f"❌ 列出任务失败: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--config', '-c', help='配置文件路径')
@click.pass_context
def config(ctx, config):
    """显示当前配置"""
    try:
        # 确定配置文件路径
        config_path = config or ctx.obj.get('config_path')
        
        # 创建配置管理器
        config_manager = ConfigManager(config_path)
        
        # 获取所有配置
        all_config = config_manager.get_all()
        
        click.echo("⚙️  当前配置:")
        click.echo("=" * 40)
        
        # 格式化输出配置
        def print_config(data, indent=0):
            for key, value in data.items():
                if isinstance(value, dict):
                    click.echo("  " * indent + f"{key}:")
                    print_config(value, indent + 1)
                else:
                    click.echo("  " * indent + f"{key}: {value}")
        
        print_config(all_config)
        
        # 显示配置文件路径
        config_file = config_manager.get_config_path()
        if config_file:
            click.echo(f"\n📁 配置文件: {config_file}")
        else:
            click.echo("\n📁 使用默认配置")
            
    except Exception as e:
        click.echo(f"❌ 显示配置失败: {e}", err=True)
        sys.exit(1)


def main():
    """主函数"""
    try:
        cli()
    except KeyboardInterrupt:
        click.echo("\n🛑 操作已取消")
        sys.exit(0)
    except Exception as e:
        click.echo(f"❌ 发生错误: {e}", err=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
