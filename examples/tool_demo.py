"""
工具调用演示
展示如何使用 hPy-LLMCLI 的工具系统
"""

import sys
import os
import json

# 添加库路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib", "hPy-LLMCLI"))

from config import load_config
from llm_client import LLMClient
from logger import setup_logger
from tool_manage import discover_tools, get_all_tools, call_tool, list_tools

def setup_tools_demo():
    """设置工具演示环境"""
    print("🔧 Tool System Demo")
    print("=" * 40)
    
    # 加载配置
    config = load_config("../config.yaml")
    
    # 设置日志
    logger = setup_logger("ToolDemo", config.get_logging_config())
    
    # 发现工具
    tools_dir = "../lib/hPy-LLMCLI/tools"
    tool_count = discover_tools(tools_dir)
    tools = get_all_tools()
    
    print(f"✅ Loaded {tool_count} tool modules")
    print(f"📊 Available tools: {len(tools)}")
    
    return config, tools

def demo_direct_tool_calls():
    """直接工具调用演示"""
    print("\n🛠️  Direct Tool Call Demo")
    print("-" * 30)
    
    config, tools = setup_tools_demo()
    
    # 演示文件操作
    print("\n1. File Operations Demo:")
    
    # 创建测试文件
    test_content = "Hello from hPy-LLMCLI!\\nThis is a test file.\\nCreated by tool demo."
    result = call_tool("write_file", {"file_path": "test_demo.txt", "content": test_content})
    print(f"   Write file: {result}")
    
    # 读取文件
    result = call_tool("read_file", {"file_path": "test_demo.txt"})
    print(f"   Read file: {result[:100]}...")
    
    # 获取文件信息
    result = call_tool("get_file_info", {"file_path": "test_demo.txt"})
    print(f"   File info: {result}")
    
    # 演示目录操作
    print("\\n2. Directory Operations Demo:")
    
    result = call_tool("get_current_directory", {})
    print(f"   Current dir: {result}")
    
    result = call_tool("list_directory", {"path": "."})
    print(f"   Directory listing: {result[:200]}...")
    
    # 演示代码执行
    print("\\n3. Code Execution Demo:")
    
    test_code = """
import math
result = math.sqrt(16) + math.pi
print(f"Square root of 16 plus pi: {result}")
"""
    
    result = call_tool("execute_python", {"code": test_code.strip()})
    print(f"   Code execution: {result}")
    
    # 演示文本处理
    print("\\n4. Text Processing Demo:")
    
    test_text = "Hello World! This is a TEST string with MIXED case."
    result = call_tool("count_words", {"text": test_text})
    print(f"   Word count: {result}")
    
    result = call_tool("format_text", {"text": test_text, "operation": "lower"})
    print(f"   Text format: {result[:100]}...")
    
    # 清理测试文件
    result = call_tool("delete_file", {"file_path": "test_demo.txt"})
    print(f"\\n🧹 Cleanup: {result}")

def demo_llm_with_tools():
    """LLM + 工具集成演示"""
    print("\\n🤖 LLM + Tools Integration Demo")
    print("-" * 35)
    
    config, tools = setup_tools_demo()
    
    # 创建LLM客户端
    llm_config = config.get_llm_config()
    client = LLMClient(
        api_key=llm_config.get("api_key"),
        api_base=llm_config.get("api_base"),
        model=llm_config.get("model")
    )
    
    # 测试连接
    success, message = client.test_connection()
    if not success:
        print(f"❌ Connection failed: {message}")
        return
    
    print(f"✅ {message}")
    
    # 准备对话
    messages = [
        {
            "role": "system", 
            "content": "You are a helpful coding assistant. You can use the available tools to help users with file operations, code execution, and text processing. Always explain what tools you're using and why."
        },
        {
            "role": "user", 
            "content": "Please create a Python script that calculates the factorial of 5, save it to a file called 'factorial.py', then execute it to show the result."
        }
    ]
    
    print(f"\\n📨 User request:")
    print(f"   {messages[1]['content']}")
    
    # 发送请求
    response = client.chat_completion(
        messages=messages,
        tools=tools,
        temperature=0.7,
        max_tokens=2000
    )
    
    if "error" in response:
        print(f"❌ Error: {response['error']}")
        return
    
    # 处理响应
    assistant_message = response["choices"][0]["message"]
    messages.append(assistant_message)
    
    # 检查工具调用
    tool_calls = client.extract_tool_calls(response)
    
    if tool_calls:
        print(f"\\n🔧 Assistant wants to use {len(tool_calls)} tool(s):")
        
        for tool_call in tool_calls:
            tool_name = tool_call["function"]["name"]
            arguments = ujson.loads(tool_call["function"]["arguments"])
            tool_call_id = tool_call["id"]
            
            print(f"   - {tool_name} with args: {arguments}")
            
            # 执行工具
            result = call_tool(tool_name, arguments)
            print(f"     Result: {str(result)[:150]}...")
            
            # 创建工具结果消息
            tool_message = client.create_tool_message(tool_call_id, str(result))
            messages.append(tool_message)
        
        # 获取最终回复
        print("\\n🤖 Getting final response...")
        
        final_response = client.chat_completion(
            messages=messages,
            tools=tools,
            temperature=0.7,
            max_tokens=1000
        )
        
        if "error" not in final_response:
            final_content = client.get_response_content(final_response)
            print(f"\\n🎯 Final Assistant Response:")
            print(f"{final_content}")
        else:
            print(f"❌ Error getting final response: {final_response['error']}")
    
    else:
        # 直接回复，没有工具调用
        content = client.get_response_content(response)
        print(f"\\n🤖 Assistant Response:")
        print(f"{content}")

def list_available_tools():
    """列出所有可用工具"""
    print("\\n📋 Available Tools List")
    print("-" * 25)
    
    config, tools = setup_tools_demo()
    list_tools()

if __name__ == "__main__":
    try:
        # 运行演示
        demo_direct_tool_calls()
        
        print("\\n" + "=" * 60)
        
        # 询问是否继续LLM集成演示
        try:
            continue_demo = input("\\n🤖 Run LLM + Tools demo? (y/n): ").strip().lower()
            if continue_demo in ['y', 'yes']:
                demo_llm_with_tools()
        except (KeyboardInterrupt, EOFError):
            print("\\n👋 Demo interrupted!")
        
        # 显示所有工具
        list_available_tools()
    
    except Exception as e:
        print(f"❌ Error running tool demo: {e}")
        import traceback
        traceback.print_exc()