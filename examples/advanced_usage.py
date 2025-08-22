"""
Desktop Tiny Agent 高级使用示例
展示所有创新功能的使用方法
"""

import asyncio
import time
from pathlib import Path
from typing import Dict, Any

from desktop_tiny_agent import Agent
from desktop_tiny_agent.core.ai_enhancer import AIEnhancer
from desktop_tiny_agent.core.advanced_scheduler import AdvancedScheduler, TaskPriority
from desktop_tiny_agent.web.app import create_web_manager
from desktop_tiny_agent.plugins.marketplace import PluginMarketplace


def demo_ai_enhancement():
    """演示 AI 增强功能"""
    print("🚀 演示 AI 增强功能")
    print("=" * 50)
    
    # 创建配置管理器
    from desktop_tiny_agent.core.config import ConfigManager
    config_manager = ConfigManager("config/advanced_config.yaml")
    
    # 创建 AI 增强器
    ai_enhancer = AIEnhancer(config_manager)
    
    # 演示自然语言解析
    test_inputs = [
        "帮我复制桌面上的重要文件到备份文件夹",
        "检查系统性能状态",
        "整理下载文件夹中的文件",
        "监控网络连接情况"
    ]
    
    for user_input in test_inputs:
        print(f"\n用户输入: {user_input}")
        parsed_task = ai_enhancer.parse_natural_language(user_input)
        
        print(f"  任务类型: {parsed_task.task_type.value}")
        print(f"  任务名称: {parsed_task.task_name}")
        print(f"  置信度: {parsed_task.confidence:.2f}")
        print(f"  建议插件: {', '.join(parsed_task.suggested_plugins)}")
        print(f"  参数: {parsed_task.parameters}")
    
    # 演示任务推荐
    print(f"\n📋 智能任务推荐:")
    recommendations = ai_enhancer.recommend_tasks()
    for i, rec in enumerate(recommendations[:5], 1):
        print(f"  {i}. {rec['task_name']} - {rec['description']}")
        print(f"     优先级: {rec['priority']}, 原因: {rec['reason']}")
    
    # 演示任务优化
    print(f"\n🔧 任务执行优化建议:")
    execution_history = [
        {"execution_time": 45, "success": True, "cpu_usage": 75, "memory_usage": 80},
        {"execution_time": 52, "success": True, "cpu_usage": 78, "memory_usage": 82},
        {"execution_time": 38, "success": False, "cpu_usage": 65, "memory_usage": 70},
        {"execution_time": 48, "success": True, "cpu_usage": 72, "memory_usage": 78}
    ]
    
    optimization = ai_enhancer.optimize_task_execution("file_cleanup", execution_history)
    print(f"  任务: {optimization['task_name']}")
    print(f"  执行次数: {optimization['execution_count']}")
    print(f"  平均执行时间: {optimization['average_execution_time']:.2f}秒")
    print(f"  成功率: {optimization['success_rate']:.2%}")
    print(f"  优化建议:")
    for suggestion in optimization['optimization_suggestions']:
        print(f"    - {suggestion}")


def demo_advanced_scheduler():
    """演示高级任务调度器"""
    print("\n\n🎯 演示高级任务调度器")
    print("=" * 50)
    
    # 创建配置管理器
    from desktop_tiny_agent.core.config import ConfigManager
    config_manager = ConfigManager("config/advanced_config.yaml")
    
    # 创建高级调度器
    scheduler = AdvancedScheduler(config_manager)
    
    # 启动调度器
    scheduler.start()
    
    # 添加任务
    print("📝 添加任务到调度器:")
    
    # 高优先级任务
    scheduler.add_task(
        task_id="backup_critical_files",
        task_name="备份关键文件",
        priority=TaskPriority.CRITICAL,
        estimated_duration=120.0,
        resource_requirements={"cpu_percent": 30, "memory_mb": 512},
        timeout=300,
        tags=["backup", "critical"],
        metadata={"importance": "high", "backup_type": "full"}
    )
    
    # 依赖任务
    scheduler.add_task(
        task_id="cleanup_temp_files",
        task_name="清理临时文件",
        priority=TaskPriority.NORMAL,
        dependencies=["backup_critical_files"],
        estimated_duration=60.0,
        resource_requirements={"cpu_percent": 20, "memory_mb": 256},
        tags=["cleanup", "maintenance"]
    )
    
    # 系统监控任务
    scheduler.add_task(
        task_id="system_health_check",
        task_name="系统健康检查",
        priority=TaskPriority.HIGH,
        estimated_duration=30.0,
        resource_requirements={"cpu_percent": 15, "memory_mb": 128},
        tags=["monitoring", "health"],
        metadata={"check_interval": 300}
    )
    
    # 获取就绪任务
    print(f"\n✅ 就绪任务:")
    ready_tasks = scheduler.get_ready_tasks()
    for task in ready_tasks:
        print(f"  - {task.task_name} (优先级: {task.priority.value})")
    
    # 获取任务状态
    print(f"\n📊 任务状态:")
    for task_id in ["backup_critical_files", "cleanup_temp_files", "system_health_check"]:
        status = scheduler.get_task_status(task_id)
        print(f"  {task_id}: {status.value if status else 'unknown'}")
    
    # 获取性能指标
    print(f"\n📈 调度器性能指标:")
    metrics = scheduler.get_performance_metrics()
    for key, value in metrics.items():
        print(f"  {key}: {value}")
    
    # 等待一段时间让任务执行
    print(f"\n⏳ 等待任务执行...")
    time.sleep(3)
    
    # 停止调度器
    scheduler.stop()


def demo_plugin_marketplace():
    """演示插件市场功能"""
    print("\n\n🛒 演示插件市场功能")
    print("=" * 50)
    
    # 创建配置管理器
    from desktop_tiny_agent.core.config import ConfigManager
    config_manager = ConfigManager("config/advanced_config.yaml")
    
    # 创建插件市场
    marketplace = PluginMarketplace(config_manager)
    
    # 搜索插件
    print("🔍 搜索插件:")
    search_results = marketplace.search_plugins(
        query="file management",
        tags=["file", "management"],
        min_rating=4.0
    )
    
    for i, plugin in enumerate(search_results[:3], 1):
        print(f"  {i}. {plugin.metadata.name} v{plugin.metadata.version}")
        print(f"     描述: {plugin.metadata.description}")
        print(f"     作者: {plugin.metadata.author}")
        print(f"     评分: {plugin.metadata.rating:.1f}")
        print(f"     下载量: {plugin.metadata.downloads}")
        print(f"     标签: {', '.join(plugin.metadata.tags)}")
    
    # 检查已安装插件
    print(f"\n📦 已安装插件:")
    installed_plugins = marketplace.list_installed_plugins()
    if installed_plugins:
        for plugin in installed_plugins:
            print(f"  - {plugin.name} v{plugin.version}")
    else:
        print("  暂无已安装插件")
    
    # 检查可用更新
    print(f"\n🔄 检查可用更新:")
    updates = marketplace.check_for_updates()
    if updates:
        for update in updates:
            print(f"  - {update['plugin_name']}: {update['current_version']} -> {update['latest_version']}")
    else:
        print("  所有插件都是最新版本")


def demo_web_interface():
    """演示 Web 管理界面"""
    print("\n\n🌐 演示 Web 管理界面")
    print("=" * 50)
    
    # 创建配置管理器
    from desktop_tiny_agent.core.config import ConfigManager
    config_manager = ConfigManager("config/advanced_config.yaml")
    
    # 创建 Web 管理器
    web_manager = create_web_manager(config_manager)
    
    print("✅ Web 管理器已创建")
    print("🚀 启动 Web 界面...")
    print("📱 访问地址: http://localhost:5000")
    print("🔧 按 Ctrl+C 停止服务")
    
    try:
        # 启动 Web 服务
        web_manager.start(host="127.0.0.1", port=5000, debug=False)
    except KeyboardInterrupt:
        print("\n🛑 收到停止信号")
        web_manager.stop()
        print("✅ Web 服务已停止")


async def demo_async_features():
    """演示异步功能"""
    print("\n\n⚡ 演示异步功能")
    print("=" * 50)
    
    # 创建配置管理器
    from desktop_tiny_agent.core.config import ConfigManager
    config_manager = ConfigManager("config/advanced_config.yaml")
    
    # 创建代理实例
    agent = Agent("config/advanced_config.yaml")
    
    print("🔄 异步加载插件...")
    
    # 异步加载插件
    success = await agent.load_plugin_async("file_manager")
    print(f"  文件管理插件: {'✅ 成功' if success else '❌ 失败'}")
    
    success = await agent.load_plugin_async("system_monitor")
    print(f"  系统监控插件: {'✅ 成功' if success else '❌ 失败'}")
    
    # 异步启动代理
    print("\n🚀 异步启动代理...")
    success = await agent.start_async()
    if success:
        print("✅ 代理启动成功")
        
        # 为异步演示注册并执行一个真实可用的任务
        print("\n🎯 异步执行任务...")
        def list_dir_here(path: str = "."):
            # 通过插件管理器在已加载插件中查找任务
            return agent.plugin_manager.execute_task_across_plugins("list_directory", path=path)

        # 注册任务，名称与执行时保持一致
        try:
            agent.task_scheduler.register_task(name="list_directory", function=list_dir_here)
        except Exception:
            pass

        result = await agent.execute_task_async("list_directory", path=".")
        print(f"  任务结果: {result}")
        
        # 异步调度任务（注册可用任务并使用简化 schedule 格式，如 '300' 表示300秒）
        print("\n⏰ 异步调度任务...")
        def get_sys_info():
            return agent.plugin_manager.execute_plugin_task("system_monitor", "get_system_info")

        try:
            agent.task_scheduler.register_task(name="get_system_info", function=get_sys_info)
        except Exception:
            pass

        success = await agent.schedule_task_async("get_system_info", "300")
        print(f"  任务调度: {'✅ 成功' if success else '❌ 失败'}")
        
        # 异步停止代理
        print("\n🛑 异步停止代理...")
        await agent.stop_async()
        print("✅ 代理已停止")
    else:
        print("❌ 代理启动失败")


def demo_integration():
    """演示功能集成"""
    print("\n\n🔗 演示功能集成")
    print("=" * 50)
    
    # 创建配置管理器
    from desktop_tiny_agent.core.config import ConfigManager
    config_manager = ConfigManager("config/advanced_config.yaml")
    
    # 创建所有组件
    agent = Agent("config/advanced_config.yaml")
    ai_enhancer = AIEnhancer(config_manager)
    advanced_scheduler = AdvancedScheduler(config_manager)
    marketplace = PluginMarketplace(config_manager)
    
    print("✅ 所有组件已创建")
    
    # 演示组件协作
    print("\n🤝 组件协作演示:")
    
    # 1. AI 推荐任务
    recommendations = ai_enhancer.recommend_tasks()
    if recommendations:
        recommended_task = recommendations[0]
        print(f"  AI 推荐任务: {recommended_task['task_name']}")
        
        # 2. 添加到调度器
        success = advanced_scheduler.add_task(
            task_id=f"ai_recommended_{int(time.time())}",
            task_name=recommended_task['task_name'],
            priority=TaskPriority.NORMAL,
            estimated_duration=60.0,
            tags=["ai_recommended"]
        )
        print(f"  添加到调度器: {'✅ 成功' if success else '❌ 失败'}")
    
    # 3. 启动调度器
    advanced_scheduler.start()
    print("  ✅ 调度器已启动")
    
    # 4. 等待任务执行
    time.sleep(2)
    
    # 5. 获取性能指标
    metrics = advanced_scheduler.get_performance_metrics()
    print(f"  调度器指标: {metrics}")
    
    # 6. 停止调度器
    advanced_scheduler.stop()
    print("  ✅ 调度器已停止")


def main():
    """主函数"""
    print("🚀 Desktop Tiny Agent 高级功能演示")
    print("=" * 60)
    
    try:
        # 演示各个功能模块
        demo_ai_enhancement()
        demo_advanced_scheduler()
        demo_plugin_marketplace()
        
        # 询问是否启动 Web 界面
        print(f"\n❓ 是否启动 Web 管理界面? (y/n): ", end="")
        user_input = input().strip().lower()
        
        if user_input in ['y', 'yes', '是']:
            demo_web_interface()
        else:
            print("⏭️  跳过 Web 界面演示")
        
        # 演示异步功能
        print(f"\n❓ 是否演示异步功能? (y/n): ", end="")
        user_input = input().strip().lower()
        
        if user_input in ['y', 'yes', '是']:
            asyncio.run(demo_async_features())
        else:
            print("⏭️  跳过异步功能演示")
        
        # 演示功能集成
        demo_integration()
        
        print(f"\n🎉 所有演示完成!")
        print("💡 查看 config/advanced_config.yaml 了解详细配置")
        print("📚 查看文档了解更多使用方法")
        
    except KeyboardInterrupt:
        print("\n🛑 演示被用户中断")
    except Exception as e:
        print(f"\n❌ 演示过程中发生错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
