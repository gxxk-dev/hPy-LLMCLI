"""
编码助手示例
展示如何使用 hPy-LLMCLI 作为编程助手
"""

import sys
import os

# 添加库路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib", "hPy-LLMCLI"))

from config import load_config
from llm_client import LLMClient
from logger import setup_logger
from tool_manage import discover_tools, get_all_tools, call_tool
import json

class CodingAssistant:
    """编码助手类"""
    
    def __init__(self):
        self.config = load_config("../config.yaml")
        self.logger = setup_logger("CodingAssistant", self.config.get_logging_config())
        
        # 设置工具
        tools_dir = "../lib/hPy-LLMCLI/tools"
        discover_tools(tools_dir)
        self.tools = get_all_tools()
        
        # 设置LLM客户端
        llm_config = self.config.get_llm_config()
        self.client = LLMClient(
            api_key=llm_config.get("api_key"),
            api_base=llm_config.get("api_base"),
            model=llm_config.get("model")
        )
        
        self.conversation = [
            {
                "role": "system",
                "content": """You are an expert coding assistant specialized in Python and MicroPython development. 

Available capabilities:
1. File Operations: Create, read, write, delete files and directories
2. Code Execution: Run Python code and see results
3. Text Processing: Analyze, format, and manipulate text
4. Project Management: Navigate directories, search files

Guidelines:
- Always explain what you're doing and why
- Use tools to demonstrate concepts with working code
- Provide complete, runnable examples
- Consider MicroPython limitations when relevant
- Help debug and improve code quality

When users ask for help with coding tasks, use the available tools to create, test, and demonstrate solutions."""
            }
        ]
    
    def test_connection(self):
        """测试API连接"""
        success, message = self.client.test_connection()
        return success, message
    
    def ask_assistant(self, question):
        """向助手提问"""
        # 添加用户问题
        self.conversation.append({"role": "user", "content": question})
        
        # 发送请求
        response = self.client.chat_completion(
            messages=self.conversation,
            tools=self.tools,
            temperature=0.3,  # 编程任务使用较低温度
            max_tokens=2000
        )
        
        if "error" in response:
            return f"Error: {response['error']}"
        
        # 处理响应
        assistant_message = response["choices"][0]["message"]
        self.conversation.append(assistant_message)
        
        # 处理工具调用
        tool_calls = self.client.extract_tool_calls(response)
        if tool_calls:
            self._handle_tool_calls(tool_calls)
        
        # 返回助手回复
        return self.client.get_response_content(response)
    
    def _handle_tool_calls(self, tool_calls):
        """处理工具调用"""
        print("\\n🔧 Assistant is using tools:")
        
        for tool_call in tool_calls:
            try:
                tool_name = tool_call["function"]["name"]
                arguments = ujson.loads(tool_call["function"]["arguments"])
                tool_call_id = tool_call["id"]
                
                print(f"   📌 {tool_name}: {arguments}")
                
                # 执行工具
                result = call_tool(tool_name, arguments)
                
                # 添加工具结果到对话
                tool_message = self.client.create_tool_message(tool_call_id, str(result))
                self.conversation.append(tool_message)
                
                print(f"      ✅ Result: {str(result)[:100]}...")
                
            except Exception as e:
                print(f"      ❌ Tool error: {e}")
        
        # 获取最终回复
        final_response = self.client.chat_completion(
            messages=self.conversation,
            tools=self.tools,
            temperature=0.3,
            max_tokens=1000
        )
        
        if "error" not in final_response:
            final_message = final_response["choices"][0]["message"]
            self.conversation.append(final_message)

def demo_coding_tasks():
    """演示编程任务"""
    print("👨‍💻 Coding Assistant Demo")
    print("=" * 40)
    
    assistant = CodingAssistant()
    
    # 测试连接
    success, message = assistant.test_connection()
    if not success:
        print(f"❌ Connection failed: {message}")
        return
    
    print(f"✅ {message}")
    
    # 编程任务列表
    coding_tasks = [
        {
            "title": "Create a Simple Calculator",
            "question": "Create a Python calculator module that can perform basic arithmetic operations (add, subtract, multiply, divide). Save it as 'calculator.py' and demonstrate its usage."
        },
        {
            "title": "File Processing Script", 
            "question": "Write a Python script that reads a text file, counts the number of words and lines, and saves the statistics to a new file. Create a sample text file to test it."
        },
        {
            "title": "Data Structure Demo",
            "question": "Create a Python script that demonstrates how to use lists, dictionaries, and sets. Include examples of common operations for each data type."
        },
        {
            "title": "Error Handling Example",
            "question": "Write a Python function that safely reads a file and handles various types of errors (file not found, permission denied, etc.). Show how to use try-except blocks properly."
        }
    ]
    
    print("\\nAvailable coding tasks:")
    for i, task in enumerate(coding_tasks, 1):
        print(f"{i}. {task['title']}")
    
    try:
        choice = input("\\n🔢 Select a task (1-4) or 'custom' for your own: ").strip()
        
        if choice == 'custom':
            question = input("\\n💭 Enter your coding question: ").strip()
            if not question:
                print("❌ Empty question, using default task.")
                question = coding_tasks[0]["question"]
        else:
            try:
                task_idx = int(choice) - 1
                if 0 <= task_idx < len(coding_tasks):
                    question = coding_tasks[task_idx]["question"]
                    print(f"\\n📋 Selected: {coding_tasks[task_idx]['title']}")
                else:
                    print("❌ Invalid choice, using first task.")
                    question = coding_tasks[0]["question"]
            except ValueError:
                print("❌ Invalid input, using first task.")
                question = coding_tasks[0]["question"]
        
        print(f"\\n❓ Question: {question}")
        print("\\n🤖 Assistant is working...")
        
        # 向助手提问
        response = assistant.ask_assistant(question)
        
        print(f"\\n💡 Assistant Response:")
        print(f"{response}")
        
    except (KeyboardInterrupt, EOFError):
        print("\\n👋 Demo interrupted!")

def interactive_coding_session():
    """交互式编码会话"""
    print("\\n🔄 Interactive Coding Session")
    print("Type 'quit' to exit, 'help' for commands")
    print("-" * 40)
    
    assistant = CodingAssistant()
    
    commands = {
        'help': 'Show available commands',
        'clear': 'Clear conversation history',
        'files': 'List files in current directory',
        'quit': 'Exit the session'
    }
    
    while True:
        try:
            user_input = input("\\n💻 Coding Question: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() == 'quit':
                print("👋 Happy coding!")
                break
            
            elif user_input.lower() == 'help':
                print("\\n📋 Available commands:")
                for cmd, desc in commands.items():
                    print(f"   {cmd}: {desc}")
                continue
            
            elif user_input.lower() == 'clear':
                assistant.conversation = assistant.conversation[:1]  # Keep system message
                print("🧹 Conversation history cleared")
                continue
            
            elif user_input.lower() == 'files':
                result = call_tool("list_directory", {"path": "."})
                print(f"\\n📁 Current directory contents:\\n{result}")
                continue
            
            # 处理编程问题
            print("\\n🤖 Assistant is thinking...")
            response = assistant.ask_assistant(user_input)
            
            print(f"\\n💡 Assistant:")
            print(f"{response}")
        
        except (KeyboardInterrupt, EOFError):
            print("\\n\\n👋 Session ended. Happy coding!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    try:
        # 运行演示任务
        demo_coding_tasks()
        
        # 询问是否继续交互模式
        try:
            continue_session = input("\\n🔄 Start interactive coding session? (y/n): ").strip().lower()
            if continue_session in ['y', 'yes']:
                interactive_coding_session()
        except (KeyboardInterrupt, EOFError):
            print("\\n👋 Goodbye!")
    
    except Exception as e:
        print(f"❌ Error running coding assistant: {e}")
        import traceback
        traceback.print_exc()