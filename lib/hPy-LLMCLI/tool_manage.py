import os
import sys
import gc

_registered_tools = {}

def register_tool(name, description, parameters=None, required=None):
    """
    工具注册装饰器
    
    Args:
        name (str): 工具名称
        description (str): 工具描述
        parameters (dict): 参数定义，符合 OpenAI Function 格式
        required (list): 必需参数列表
    """
    def decorator(func):
        tool_definition = {
            "type": "function",
            "function": {
                "name": name,
                "description": description,
                "parameters": {
                    "type": "object",
                    "properties": parameters or {},
                    "required": required or []
                }
            }
        }
        
        _registered_tools[name] = {
            "definition": tool_definition,
            "function": func
        }
        return func
    return decorator

def get_all_tools():
    """获取所有注册的工具定义"""
    return [tool["definition"] for tool in _registered_tools.values()]

def call_tool(name, arguments):
    """
    调用指定的工具
    
    Args:
        name (str): 工具名称
        arguments (dict): 工具参数
        
    Returns:
        任何: 工具执行结果
    """
    if name not in _registered_tools:
        raise ValueError(f"Tool '{name}' not found")
    
    tool_func = _registered_tools[name]["function"]
    
    try:
        if isinstance(arguments, dict):
            result = tool_func(**arguments)
        else:
            result = tool_func(arguments)
        return result
    except Exception as e:
        return f"Tool execution error: {str(e)}"

def discover_tools(tools_dir="tools"):
    """
    自动发现并加载工具
    
    Args:
        tools_dir (str): 工具目录路径
    """
    if not os.path.exists(tools_dir):
        print(f"Tools directory '{tools_dir}' not found")
        return
    
    print(f"Discovering tools in: {tools_dir}")
    
    # 添加工具目录到 sys.path
    if tools_dir not in sys.path:
        sys.path.append(tools_dir)
    
    tool_count = 0
    
    # 扫描工具目录
    for filename in os.listdir(tools_dir):
        if filename.endswith('.py') and not filename.startswith('_'):
            module_name = filename[:-3]  # 移除 .py 后缀
            
            try:
                # 动态导入模块
                if module_name in sys.modules:
                    # 重新加载已存在的模块
                    del sys.modules[module_name]
                    gc.collect()
                
                module = __import__(module_name)
                tool_count += 1
                print(f"Loaded tool module: {module_name}")
                
            except Exception as e:
                print(f"Failed to load tool module '{module_name}': {e}")
    
    print(f"Total tools discovered: {len(_registered_tools)}")
    print(f"Available tools: {list(_registered_tools.keys())}")
    
    return len(_registered_tools)

def get_tool_info():
    """获取工具信息摘要"""
    info = {
        "total_tools": len(_registered_tools),
        "tool_names": list(_registered_tools.keys()),
        "tools": {}
    }
    
    for name, tool in _registered_tools.items():
        info["tools"][name] = {
            "description": tool["definition"]["function"]["description"],
            "parameters": tool["definition"]["function"]["parameters"]["properties"].keys()
        }
    
    return info

def clear_tools():
    """清空所有注册的工具"""
    global _registered_tools
    _registered_tools = {}
    print("All tools cleared")

def list_tools():
    """列出所有可用工具"""
    if not _registered_tools:
        print("No tools registered")
        return
    
    print("Registered Tools:")
    print("-" * 50)
    for name, tool in _registered_tools.items():
        func_info = tool["definition"]["function"]
        print(f"Name: {name}")
        print(f"Description: {func_info['description']}")
        
        if func_info["parameters"]["properties"]:
            print("Parameters:")
            for param, details in func_info["parameters"]["properties"].items():
                required = " (required)" if param in func_info["parameters"].get("required", []) else ""
                print(f"  - {param}: {details.get('type', 'unknown')}{required} - {details.get('description', 'No description')}")
        else:
            print("Parameters: None")
        
        print("-" * 50)