import sys
import gc
sys.path.append('../')
from tool_manage import register_tool

@register_tool(
    name="execute_python",
    description="执行Python代码并返回结果",
    parameters={
        "code": {"type": "string", "description": "要执行的Python代码"}
    },
    required=["code"]
)
def execute_python(code):
    """执行Python代码并返回结果"""
    try:
        # 准备执行环境
        local_vars = {}
        global_vars = {
            '__builtins__': __builtins__,
            'print': print
        }
        
        # 捕获输出
        old_stdout = sys.stdout
        import io
        captured_output = io.StringIO()
        sys.stdout = captured_output
        
        try:
            # 执行代码
            exec(code, global_vars, local_vars)
            
            # 获取输出
            output = captured_output.getvalue()
            
            # 如果没有输出，尝试获取最后一个表达式的值
            if not output:
                try:
                    # 尝试将代码作为表达式求值
                    result = eval(code, global_vars, local_vars)
                    if result is not None:
                        output = str(result)
                except:
                    pass
            
            return f"Code executed successfully:\n{output}" if output else "Code executed successfully (no output)"
        
        finally:
            # 恢复输出
            sys.stdout = old_stdout
    
    except Exception as e:
        return f"Error executing code: {str(e)}"
    finally:
        gc.collect()

@register_tool(
    name="evaluate_expression",
    description="计算Python表达式的值",
    parameters={
        "expression": {"type": "string", "description": "要计算的表达式"}
    },
    required=["expression"]
)
def evaluate_expression(expression):
    """计算Python表达式的值"""
    try:
        # 安全的全局环境
        safe_globals = {
            '__builtins__': {
                'abs': abs, 'all': all, 'any': any, 'bin': bin, 'bool': bool,
                'chr': chr, 'dict': dict, 'divmod': divmod, 'enumerate': enumerate,
                'filter': filter, 'float': float, 'hex': hex, 'int': int,
                'len': len, 'list': list, 'map': map, 'max': max, 'min': min,
                'oct': oct, 'ord': ord, 'pow': pow, 'range': range, 'reversed': reversed,
                'round': round, 'set': set, 'sorted': sorted, 'str': str, 'sum': sum,
                'tuple': tuple, 'zip': zip
            }
        }
        
        result = eval(expression, safe_globals, {})
        return f"Expression result: {result}"
    
    except Exception as e:
        return f"Error evaluating expression: {str(e)}"

@register_tool(
    name="check_syntax",
    description="检查Python代码的语法是否正确",
    parameters={
        "code": {"type": "string", "description": "要检查的Python代码"}
    },
    required=["code"]
)
def check_syntax(code):
    """检查Python代码的语法是否正确"""
    try:
        compile(code, '<string>', 'exec')
        return "Syntax is correct"
    except SyntaxError as e:
        return f"Syntax error: {e.msg} (line {e.lineno}, column {e.offset})"
    except Exception as e:
        return f"Error checking syntax: {str(e)}"

@register_tool(
    name="format_code",
    description="简单格式化Python代码",
    parameters={
        "code": {"type": "string", "description": "要格式化的Python代码"}
    },
    required=["code"]
)
def format_code(code):
    """简单格式化Python代码"""
    try:
        # 简单的代码格式化（基础版本）
        lines = code.split('\n')
        formatted_lines = []
        indent_level = 0
        
        for line in lines:
            stripped = line.strip()
            if not stripped:
                formatted_lines.append('')
                continue
            
            # 减少缩进的关键字
            if stripped.startswith(('except', 'elif', 'else', 'finally')):
                current_indent = max(0, indent_level - 1)
            else:
                current_indent = indent_level
            
            # 添加格式化的行
            formatted_lines.append('    ' * current_indent + stripped)
            
            # 增加缩进的关键字
            if stripped.endswith(':') and any(stripped.startswith(kw) for kw in 
                ['def', 'class', 'if', 'elif', 'else', 'for', 'while', 'try', 'except', 'finally', 'with']):
                indent_level += 1
            elif stripped.startswith(('return', 'break', 'continue', 'pass', 'raise')):
                pass  # 这些语句不影响缩进
        
        formatted_code = '\n'.join(formatted_lines)
        return f"Formatted code:\n{formatted_code}"
    
    except Exception as e:
        return f"Error formatting code: {str(e)}"

@register_tool(
    name="get_python_info",
    description="获取Python环境信息",
    parameters={},
    required=[]
)
def get_python_info():
    """获取Python环境信息"""
    try:
        import sys
        import platform
        
        info = []
        info.append(f"Python Version: {sys.version}")
        info.append(f"Platform: {platform.platform()}")
        info.append(f"Implementation: {platform.python_implementation()}")
        info.append(f"Memory Info: Available modules count: {len(sys.modules)}")
        
        # MicroPython 特定信息
        try:
            import micropython
            info.append("Running on MicroPython")
            # 尝试获取内存信息
            try:
                mem_info = micropython.mem_info()
                info.append(f"Memory info: {mem_info}")
            except:
                pass
        except ImportError:
            info.append("Running on standard Python")
        
        return "\n".join(info)
    
    except Exception as e:
        return f"Error getting Python info: {str(e)}"