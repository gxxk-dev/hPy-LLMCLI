import os
import sys
sys.path.append('../')
from tool_manage import register_tool

@register_tool(
    name="read_file",
    description="读取文件内容",
    parameters={
        "file_path": {"type": "string", "description": "要读取的文件路径"}
    },
    required=["file_path"]
)
def read_file(file_path):
    """读取文件内容"""
    try:
        if not os.path.exists(file_path):
            return f"Error: File '{file_path}' not found"
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return f"File content ({len(content)} characters):\n{content}"
    except Exception as e:
        return f"Error reading file: {str(e)}"

@register_tool(
    name="write_file",
    description="写入内容到文件",
    parameters={
        "file_path": {"type": "string", "description": "目标文件路径"},
        "content": {"type": "string", "description": "要写入的内容"}
    },
    required=["file_path", "content"]
)
def write_file(file_path, content):
    """写入内容到文件"""
    try:
        # 确保目录存在
        directory = os.path.dirname(file_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return f"Successfully wrote {len(content)} characters to '{file_path}'"
    except Exception as e:
        return f"Error writing file: {str(e)}"

@register_tool(
    name="append_file",
    description="追加内容到文件末尾",
    parameters={
        "file_path": {"type": "string", "description": "目标文件路径"},
        "content": {"type": "string", "description": "要追加的内容"}
    },
    required=["file_path", "content"]
)
def append_file(file_path, content):
    """追加内容到文件末尾"""
    try:
        with open(file_path, 'a', encoding='utf-8') as f:
            f.write(content)
        
        return f"Successfully appended {len(content)} characters to '{file_path}'"
    except Exception as e:
        return f"Error appending to file: {str(e)}"

@register_tool(
    name="delete_file",
    description="删除文件",
    parameters={
        "file_path": {"type": "string", "description": "要删除的文件路径"}
    },
    required=["file_path"]
)
def delete_file(file_path):
    """删除文件"""
    try:
        if not os.path.exists(file_path):
            return f"Error: File '{file_path}' not found"
        
        os.remove(file_path)
        return f"Successfully deleted '{file_path}'"
    except Exception as e:
        return f"Error deleting file: {str(e)}"

@register_tool(
    name="file_exists",
    description="检查文件是否存在",
    parameters={
        "file_path": {"type": "string", "description": "要检查的文件路径"}
    },
    required=["file_path"]
)
def file_exists(file_path):
    """检查文件是否存在"""
    try:
        exists = os.path.exists(file_path)
        if exists:
            stat = os.stat(file_path)
            size = stat.st_size
            return f"File '{file_path}' exists (size: {size} bytes)"
        else:
            return f"File '{file_path}' does not exist"
    except Exception as e:
        return f"Error checking file: {str(e)}"

@register_tool(
    name="get_file_info",
    description="获取文件详细信息",
    parameters={
        "file_path": {"type": "string", "description": "文件路径"}
    },
    required=["file_path"]
)
def get_file_info(file_path):
    """获取文件详细信息"""
    try:
        if not os.path.exists(file_path):
            return f"Error: File '{file_path}' not found"
        
        stat = os.stat(file_path)
        info = {
            "path": file_path,
            "size": stat.st_size,
            "modified": stat.st_mtime,
            "is_file": os.path.isfile(file_path),
            "is_directory": os.path.isdir(file_path)
        }
        
        result = f"File Info for '{file_path}':\n"
        result += f"  Size: {info['size']} bytes\n"
        result += f"  Type: {'File' if info['is_file'] else 'Directory' if info['is_directory'] else 'Other'}\n"
        result += f"  Modified: {info['modified']}\n"
        
        return result
    except Exception as e:
        return f"Error getting file info: {str(e)}"