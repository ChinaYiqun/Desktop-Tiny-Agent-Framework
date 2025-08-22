"""
Desktop Tiny Agent 基本使用示例

这个示例展示了框架的核心功能，包括：
- 创建和配置代理
- 加载插件
- 执行任务
- 任务调度
"""

import asyncio
import time
from pathlib import Path

from desktop_tiny_agent import Agent


def main():
    """主函数"""
    print("🚀 Desktop Tiny Agent 基本使用示例")
    print("=" * 50)
    
    # 创建代理实例
    print("\n1. 创建代理实例...")
    agent = Agent()
    
    try:
        # 加载插件
        print("\n2. 加载插件...")
        if agent.load_plugin("system_monitor"):
            print("✅ 系统监控插件加载成功")
        else:
            print("❌ 系统监控插件加载失败")
        
        if agent.load_plugin("file_manager"):
            print("✅ 文件管理插件加载成功")
        else:
            print("❌ 文件管理插件加载失败")
        
        # 启动代理
        print("\n3. 启动代理...")
        if agent.start():
            print("✅ 代理启动成功")
        else:
            print("❌ 代理启动失败")
            return
        
        # 显示代理状态
        print("\n4. 代理状态:")
        status = agent.get_status()
        print(f"   运行状态: {'🟢 运行中' if status['running'] else '🔴 已停止'}")
        print(f"   已加载插件: {status['plugins_loaded']}")
        print(f"   可用任务: {status['tasks_available']}")
        
        # 列出可用任务
        print("\n5. 可用任务:")
        tasks = agent.list_tasks()
        for task in tasks:
            print(f"   • {task['name']}")
        
        # 执行系统监控任务
        print("\n6. 执行系统监控任务...")
        try:
            system_info = agent.execute_task("get_system_info")
            if "error" not in system_info:
                print("✅ 系统信息获取成功:")
                print(f"   平台: {system_info.get('platform', 'N/A')}")
                print(f"   CPU核心数: {system_info.get('cpu_count', 'N/A')}")
                print(f"   启动时间: {system_info.get('boot_time', 'N/A')}")
            else:
                print(f"❌ 获取系统信息失败: {system_info['error']}")
        except Exception as e:
            print(f"❌ 执行任务失败: {e}")
        
        # 执行文件管理任务
        print("\n7. 执行文件管理任务...")
        try:
            current_dir = Path.cwd()
            dir_info = agent.execute_task("list_directory", path=str(current_dir))
            if "error" not in dir_info:
                print("✅ 目录信息获取成功:")
                print(f"   路径: {dir_info.get('path', 'N/A')}")
                print(f"   文件数: {dir_info.get('total_files', 'N/A')}")
                print(f"   目录数: {dir_info.get('total_dirs', 'N/A')}")
            else:
                print(f"❌ 获取目录信息失败: {dir_info['error']}")
        except Exception as e:
            print(f"❌ 执行任务失败: {e}")
        
        # 调度任务（为演示先注册一个可调度的任务）
        print("\n8. 调度任务...")
        try:
            def scheduled_system_info():
                return agent.plugin_manager.execute_plugin_task("system_monitor", "get_system_info")

            # 注册任务
            agent.task_scheduler.register_task(
                name="scheduled_system_info",
                function=scheduled_system_info
            )

            # 使用秒数或 m/h/d 的简化格式；此处 10 表示 10 秒后
            if agent.schedule_task("scheduled_system_info", "10"):
                print("✅ 系统信息任务已调度，10秒后执行")
            else:
                print("❌ 任务调度失败")
        except Exception as e:
            print(f"❌ 注册或调度任务失败: {e}")
        
        # 等待一段时间
        print("\n9. 等待调度任务执行...")
        time.sleep(12)
        
        # 显示插件信息
        print("\n10. 插件信息:")
        plugins = agent.list_plugins()
        for plugin in plugins:
            print(f"   🔌 {plugin['name']} v{plugin['version']}")
            print(f"      描述: {plugin['description']}")
            print(f"      作者: {plugin['author']}")
            print(f"      任务数: {len(plugin['tasks'])}")
            print()
        
    except Exception as e:
        print(f"❌ 运行过程中发生错误: {e}")
    
    finally:
        # 停止代理
        print("\n11. 停止代理...")
        if agent.stop():
            print("✅ 代理已停止")
        else:
            print("❌ 停止代理失败")
        
        print("\n🎉 示例运行完成！")


def async_example():
    """异步使用示例"""
    print("\n🔄 异步使用示例")
    print("=" * 30)
    
    async def run_async_agent():
        agent = Agent()
        
        try:
            # 加载插件
            agent.load_plugin("system_monitor")
            
            # 启动代理（使用异步接口）
            await agent.start_async()
            
            # 异步执行任务
            print("异步执行系统监控任务...")
            system_info = await agent.execute_task_async("get_system_info")
            print(f"系统信息: {system_info}")
            
            # 等待一段时间
            await asyncio.sleep(5)
            
        finally:
            await agent.stop()
    
    # 运行异步示例
    asyncio.run(run_async_agent())


def context_manager_example():
    """上下文管理器示例"""
    print("\n📝 上下文管理器示例")
    print("=" * 30)
    
    try:
        with Agent() as agent:
            # 加载插件
            agent.load_plugin("system_monitor")
            
            # 执行任务
            result = agent.execute_task("get_cpu_info")
            print(f"CPU信息: {result}")
            
            print("代理将在with语句结束时自动停止")
            
    except Exception as e:
        print(f"上下文管理器示例出错: {e}")


if __name__ == "__main__":
    # 运行基本示例
    main()
    
    # 运行异步示例
    async_example()
    
    # 运行上下文管理器示例
    context_manager_example()
    
    print("\n🌟 所有示例运行完成！")
    print("\n💡 提示:")
    print("   - 查看 docs/user-guide.md 了解更多使用方法")
    print("   - 查看 plugins/ 目录了解插件开发")
    print("   - 使用 'desktop-tiny-agent --help' 查看命令行选项")
