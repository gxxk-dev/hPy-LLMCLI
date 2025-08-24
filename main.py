#!/usr/bin/env micropython
"""
hPy-LLMCLI - MicroPython LLM Client
主程序入口

使用方法:
    python main.py [config_file]
    
示例:
    python main.py
    python main.py custom_config.yaml
"""

import sys
import os

def setup_path():
    """设置模块导入路径"""
    # 获取脚本所在目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 添加 lib/hPy-LLMCLI 到 Python 路径
    lib_path = os.path.join(script_dir, "lib", "hPy-LLMCLI")
    
    if os.path.exists(lib_path):
        if lib_path not in sys.path:
            sys.path.insert(0, lib_path)
    else:
        print(f"Error: Library directory not found: {lib_path}")
        print("Please ensure the hPy-LLMCLI library is properly installed.")
        return False
    
    return True

def check_dependencies():
    """检查依赖项"""
    missing_deps = []
    
    # 检查 urequests（MicroPython 必需）
    try:
        import requests
    except ImportError:
        missing_deps.append("urequests")
    
    # 检查可选依赖
    optional_deps = []
    
    try:
        import yaml
    except ImportError:
        optional_deps.append("yaml (pyyaml)")
    
    try:
        import logging
    except ImportError:
        optional_deps.append("logging")
    
    if missing_deps:
        print("❌ Missing required dependencies:")
        for dep in missing_deps:
            print(f"   - {dep}")
        print("\nPlease install missing dependencies and try again.")
        return False
    
    if optional_deps:
        print("⚠️  Optional dependencies not found (functionality may be limited):")
        for dep in optional_deps:
            print(f"   - {dep}")
        print("\nTo install optional dependencies, use:")
        for dep in optional_deps:
            dep_name = dep.split()[0]
            print(f"   import mip; mip.install('{dep_name}')")
        print()
    
    return True

def print_banner():
    """打印程序横幅"""
    banner = """
╔════════════════════════════════════════════════════════════╗
║                    🐍 hPy-LLMCLI                           ║
║              MicroPython LLM Client v1.0.0                 ║
║                                                            ║
║  A powerful LLM client with coding tools support          ║
║  Built for MicroPython environments                       ║
╚════════════════════════════════════════════════════════════╝
    """
    print(banner)

def main():
    """主函数"""
    print_banner()
    
    # 设置导入路径
    if not setup_path():
        return 1
    
    # 检查依赖
    if not check_dependencies():
        return 1
    
    try:
        # 导入并运行主程序
        from entry import main as entry_main
        
        # 检查命令行参数
        config_file = "config.yaml"
        if len(sys.argv) > 1:
            config_file = sys.argv[1]
            
            # 检查配置文件是否存在
            if not os.path.exists(config_file):
                print(f"❌ Configuration file not found: {config_file}")
                print("Using default configuration...")
                config_file = "config.yaml"
        
        # 运行主程序
        return entry_main(config_file)
    
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Please check that all required files are in place.")
        return 1
    
    except KeyboardInterrupt:
        print("\n\n👋 Interrupted by user. Goodbye!")
        return 0
    
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    # 程序入口点
    try:
        exit_code = main()
        sys.exit(exit_code)
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)