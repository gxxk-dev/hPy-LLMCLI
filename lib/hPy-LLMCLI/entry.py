import sys
import os
import json

# 添加当前目录到路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from config import load_config, get_config
from logger import setup_logger, get_logger, log_llm_request, log_tool_call
from llm_client import LLMClient
from tool_manage import discover_tools, get_all_tools, call_tool, list_tools, get_tool_info

class HPyLLMCLI:
    """hPy-LLMCLI 主应用程序"""
    
    def __init__(self, config_file="config.yaml"):
        self.config = load_config(config_file)
        self.logger = None
        self.client = None
        self.tools = []
        self.conversation = []
        
        # 初始化组件
        self._setup_logging()
        self._setup_client()
        self._setup_tools()
    
    def _setup_logging(self):
        """设置日志"""
        log_config = self.config.get_logging_config()
        self.logger = setup_logger("hPy-LLMCLI", log_config)
        self.logger.info("hPy-LLMCLI started")
    
    def _setup_client(self):
        """设置LLM客户端"""
        llm_config = self.config.get_llm_config()
        
        # 验证配置
        is_valid, errors = self.config.validate_config()
        if not is_valid:
            self.logger.error(f"Configuration validation failed: {errors}")
            return False
        
        self.client = LLMClient(
            api_key=llm_config.get("api_key"),
            api_base=llm_config.get("api_base"),
            model=llm_config.get("model"),
            timeout=llm_config.get("timeout", 30),
            max_retries=llm_config.get("max_retries", 3)
        )
        
        self.logger.info(f"LLM client initialized (model: {llm_config.get('model')})")
        return True
    
    def _setup_tools(self):
        """设置工具系统"""
        tools_config = self.config.get_tools_config()
        
        if not tools_config.get("enabled", True):
            self.logger.info("Tools disabled in configuration")
            return
        
        tools_dir = tools_config.get("tools_dir", "tools")
        
        # 发现和加载工具
        tool_count = discover_tools(tools_dir)
        self.tools = get_all_tools()
        
        self.logger.info(f"Loaded {tool_count} tool modules, {len(self.tools)} tools available")
    
    def print_welcome(self):
        """打印欢迎信息"""
        print("=" * 60)
        print("  🐍 hPy-LLMCLI - MicroPython LLM Client")
        print("=" * 60)
        print(f"  Model: {self.config.get('llm.model')}")
        print(f"  Tools: {len(self.tools)} available")
        print("  Type 'help' for commands, 'quit' to exit")
        print("=" * 60)
    
    def print_help(self):
        """打印帮助信息"""
        print("\n📋 Available Commands:")
        print("-" * 40)
        print("  help        - Show this help")
        print("  quit/exit   - Exit the program")
        print("  clear       - Clear conversation history")
        print("  tools       - List available tools")
        print("  config      - Show current configuration")
        print("  test        - Test API connection")
        print("  info        - Show system information")
        print("-" * 40)
    
    def handle_command(self, user_input):
        """处理命令"""
        command = user_input.strip().lower()
        
        if command in ['help', '?']:
            self.print_help()
            return True
        
        elif command in ['quit', 'exit', 'q']:
            print("👋 Goodbye!")
            return False
        
        elif command == 'clear':
            self.conversation = []
            print("🧹 Conversation history cleared")
            return True
        
        elif command == 'tools':
            print("\n🔧 Available Tools:")
            print("-" * 40)
            list_tools()
            return True
        
        elif command == 'config':
            self.config.print_config()
            return True
        
        elif command == 'test':
            self.test_connection()
            return True
        
        elif command == 'info':
            self.show_system_info()
            return True
        
        return None  # 不是命令，继续处理为聊天
    
    def test_connection(self):
        """测试API连接"""
        print("\n🔍 Testing API connection...")
        success, message = self.client.test_connection()
        
        if success:
            print(f"✅ {message}")
        else:
            print(f"❌ {message}")
    
    def show_system_info(self):
        """显示系统信息"""
        print("\n📊 System Information:")
        print("-" * 40)
        
        # Python 版本信息
        print(f"Python Version: {sys.version}")
        print(f"Platform: {sys.platform}")
        
        # MicroPython 检测
        try:
            import micropython
            print("Runtime: MicroPython")
            try:
                micropython.mem_info()
            except:
                pass
        except ImportError:
            print("Runtime: Standard Python")
        
        # 配置信息
        print(f"Config File: {self.config.config_file}")
        print(f"Tools Available: {len(self.tools)}")
        print(f"Conversation Length: {len(self.conversation)}")
    
    def process_user_input(self, user_input):
        """处理用户输入"""
        # 添加用户消息到对话历史
        user_message = self.client.create_message("user", user_input)
        self.conversation.append(user_message)
        
        try:
            # 发送请求到LLM
            llm_config = self.config.get_llm_config()
            
            response = self.client.chat_completion(
                messages=self.conversation,
                tools=self.tools if self.tools else None,
                temperature=llm_config.get("temperature", 0.7),
                max_tokens=llm_config.get("max_tokens", 2048),
                stream=llm_config.get("stream", False)
            )
            
            if "error" in response:
                print(f"❌ Error: {response['error']}")
                log_llm_request(llm_config.get("model"), error=response['error'])
                return
            
            # 记录LLM请求
            try:
                usage = response.get("usage", {})
                tokens_used = usage.get("total_tokens", 0)
                log_llm_request(llm_config.get("model"), tokens_used=tokens_used)
            except:
                log_llm_request(llm_config.get("model"))
            
            # 提取工具调用
            tool_calls = self.client.extract_tool_calls(response)
            
            # 添加助手消息到对话历史
            assistant_message = response["choices"][0]["message"]
            self.conversation.append(assistant_message)
            
            # 处理工具调用
            if tool_calls:
                self._handle_tool_calls(tool_calls)
            
            # 显示回复
            content = self.client.get_response_content(response)
            if content:
                print(f"\n🤖 Assistant:\n{content}")
        
        except Exception as e:
            print(f"❌ Error processing request: {e}")
            self.logger.error(f"Error processing user input: {e}")
    
    def _handle_tool_calls(self, tool_calls):
        """处理工具调用"""
        for tool_call in tool_calls:
            try:
                tool_name = tool_call["function"]["name"]
                arguments = ujson.loads(tool_call["function"]["arguments"])
                tool_call_id = tool_call["id"]
                
                print(f"🔧 Calling tool: {tool_name}")
                self.logger.info(f"Calling tool: {tool_name} with args: {arguments}")
                
                # 调用工具
                result = call_tool(tool_name, arguments)
                
                # 记录工具调用
                log_tool_call(tool_name, arguments, result)
                
                # 创建工具结果消息
                tool_message = self.client.create_tool_message(tool_call_id, str(result))
                self.conversation.append(tool_message)
                
                print(f"📊 Tool result: {str(result)[:200]}...")
                
            except Exception as e:
                error_msg = f"Tool execution failed: {str(e)}"
                print(f"❌ {error_msg}")
                
                # 记录工具调用错误
                log_tool_call(tool_call.get("function", {}).get("name", "unknown"), 
                            tool_call.get("function", {}).get("arguments", {}), 
                            error=str(e))
                
                # 创建错误消息
                tool_message = self.client.create_tool_message(
                    tool_call.get("id", "unknown"), 
                    error_msg
                )
                self.conversation.append(tool_message)
        
        # 如果有工具调用，需要再次请求LLM以获取最终回复
        if tool_calls:
            self._get_final_response()
    
    def _get_final_response(self):
        """获取工具调用后的最终回复"""
        try:
            llm_config = self.config.get_llm_config()
            
            response = self.client.chat_completion(
                messages=self.conversation,
                tools=self.tools if self.tools else None,
                temperature=llm_config.get("temperature", 0.7),
                max_tokens=llm_config.get("max_tokens", 2048)
            )
            
            if "error" not in response:
                assistant_message = response["choices"][0]["message"]
                self.conversation.append(assistant_message)
                
                content = self.client.get_response_content(response)
                if content:
                    print(f"\n🤖 Assistant:\n{content}")
        
        except Exception as e:
            print(f"❌ Error getting final response: {e}")
    
    def run(self):
        """运行主程序"""
        self.print_welcome()
        
        while True:
            try:
                user_input = input("\n💬 You: ").strip()
                
                if not user_input:
                    continue
                
                # 检查是否为命令
                command_result = self.handle_command(user_input)
                
                if command_result is False:
                    break  # 退出程序
                elif command_result is True:
                    continue  # 命令已处理，继续循环
                
                # 处理为聊天消息
                self.process_user_input(user_input)
            
            except KeyboardInterrupt:
                print("\n\n👋 Interrupted by user. Goodbye!")
                break
            except EOFError:
                print("\n\n👋 End of input. Goodbye!")
                break
            except Exception as e:
                print(f"❌ Unexpected error: {e}")
                self.logger.error(f"Unexpected error in main loop: {e}")

def main(config_file="config.yaml"):
    """程序入口函数"""
    try:
        app = HPyLLMCLI(config_file)
        app.run()
    except Exception as e:
        print(f"❌ Failed to start hPy-LLMCLI: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    import sys
    
    # 检查命令行参数
    config_file = "config.yaml"
    if len(sys.argv) > 1:
        config_file = sys.argv[1]
    
    exit_code = main(config_file)
    sys.exit(exit_code)