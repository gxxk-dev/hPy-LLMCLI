"""
基本聊天示例
演示如何使用 hPy-LLMCLI 进行简单的聊天对话
"""

import sys
import os

# 添加库路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib", "hPy-LLMCLI"))

from config import load_config
from llm_client import LLMClient
from logger import setup_logger

def basic_chat_example():
    """基本聊天示例"""
    print("🤖 Basic Chat Example")
    print("=" * 40)
    
    # 加载配置
    config = load_config("../config.yaml")
    
    # 设置日志
    logger = setup_logger("BasicChatExample", config.get_logging_config())
    
    # 创建LLM客户端
    llm_config = config.get_llm_config()
    client = LLMClient(
        api_key=llm_config.get("api_key"),
        api_base=llm_config.get("api_base"),
        model=llm_config.get("model")
    )
    
    # 测试连接
    print("Testing API connection...")
    success, message = client.test_connection()
    if not success:
        print(f"❌ Connection failed: {message}")
        return
    
    print(f"✅ {message}")
    
    # 准备对话
    messages = [
        {"role": "system", "content": "You are a helpful assistant that provides concise and accurate responses."},
        {"role": "user", "content": "Hello! Can you tell me what is MicroPython?"}
    ]
    
    print("\n📨 Sending message to LLM...")
    print(f"User: {messages[1]['content']}")
    
    # 发送聊天请求
    response = client.chat_completion(
        messages=messages,
        temperature=0.7,
        max_tokens=500
    )
    
    if "error" in response:
        print(f"❌ Error: {response['error']}")
        return
    
    # 显示回复
    content = client.get_response_content(response)
    print(f"\n🤖 Assistant:\n{content}")
    
    # 显示使用统计
    if "usage" in response:
        usage = response["usage"]
        print(f"\n📊 Usage Statistics:")
        print(f"   Prompt tokens: {usage.get('prompt_tokens', 0)}")
        print(f"   Completion tokens: {usage.get('completion_tokens', 0)}")
        print(f"   Total tokens: {usage.get('total_tokens', 0)}")

def interactive_chat():
    """交互式聊天"""
    print("\n🔄 Interactive Chat Mode")
    print("Type 'quit' to exit")
    print("-" * 40)
    
    # 加载配置
    config = load_config("../config.yaml")
    
    # 创建LLM客户端
    llm_config = config.get_llm_config()
    client = LLMClient(
        api_key=llm_config.get("api_key"),
        api_base=llm_config.get("api_base"),
        model=llm_config.get("model")
    )
    
    # 对话历史
    conversation = [
        {"role": "system", "content": "You are a helpful assistant. Provide concise and helpful responses."}
    ]
    
    while True:
        try:
            user_input = input("\n💬 You: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("👋 Goodbye!")
                break
            
            # 添加用户消息
            conversation.append({"role": "user", "content": user_input})
            
            # 发送请求
            response = client.chat_completion(
                messages=conversation,
                temperature=0.7,
                max_tokens=1000
            )
            
            if "error" in response:
                print(f"❌ Error: {response['error']}")
                continue
            
            # 获取回复
            content = client.get_response_content(response)
            print(f"\n🤖 Assistant:\n{content}")
            
            # 添加助手回复到对话历史
            conversation.append({"role": "assistant", "content": content})
        
        except KeyboardInterrupt:
            print("\n\n👋 Chat interrupted. Goodbye!")
            break
        except EOFError:
            print("\n\n👋 End of input. Goodbye!")
            break

if __name__ == "__main__":
    try:
        basic_chat_example()
        
        # 询问是否继续交互模式
        try:
            continue_chat = input("\n🔄 Start interactive chat? (y/n): ").strip().lower()
            if continue_chat in ['y', 'yes']:
                interactive_chat()
        except (KeyboardInterrupt, EOFError):
            print("\n👋 Goodbye!")
    
    except Exception as e:
        print(f"❌ Error running example: {e}")
        import traceback
        traceback.print_exc()