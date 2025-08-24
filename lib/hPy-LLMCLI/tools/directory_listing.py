import os
import sys
sys.path.append('../')
from tool_manage import register_tool

@register_tool(
    name="list_directory",
    description="列出目录中的文件和子目录",
    parameters={
        "path": {"type": "string", "description": "要列出的目录路径，默认为当前目录"}
    },
    required=[]
)
def list_directory(path="."):
    """列出目录中的文件和子目录"""
    try:
        if not os.path.exists(path):
            return f"Error: Directory '{path}' not found"
        
        if not os.path.isdir(path):
            return f"Error: '{path}' is not a directory"
        
        items = os.listdir(path)
        
        if not items:
            return f"Directory '{path}' is empty"
        
        files = []
        directories = []
        
        for item in items:
            item_path = os.path.join(path, item)
            if os.path.isdir(item_path):
                directories.append(item)
            else:
                files.append(item)
        
        result = f"Contents of '{path}':\n"
        
        if directories:
            result += "\nDirectories:\n"
            for dir_name in sorted(directories):
                result += f"  📁 {dir_name}/\n"
        
        if files:
            result += "\nFiles:\n"
            for file_name in sorted(files):
                file_path = os.path.join(path, file_name)
                try:
                    size = os.path.getsize(file_path)
                    result += f"  📄 {file_name} ({size} bytes)\n"
                except:
                    result += f"  📄 {file_name}\n"
        
        result += f"\nTotal: {len(directories)} directories, {len(files)} files"
        
        return result
    
    except Exception as e:
        return f"Error listing directory: {str(e)}"

@register_tool(
    name="find_files",
    description="在指定目录中搜索文件",
    parameters={
        "pattern": {"type": "string", "description": "搜索模式（文件名包含此字符串）"},
        "directory": {"type": "string", "description": "搜索目录，默认为当前目录"},
        "recursive": {"type": "boolean", "description": "是否递归搜索子目录，默认为False"}
    },
    required=["pattern"]
)
def find_files(pattern, directory=".", recursive=False):
    """在指定目录中搜索文件"""
    try:
        if not os.path.exists(directory):
            return f"Error: Directory '{directory}' not found"
        
        found_files = []
        
        def search_directory(current_dir):
            try:
                for item in os.listdir(current_dir):
                    item_path = os.path.join(current_dir, item)
                    
                    if os.path.isfile(item_path):
                        if pattern.lower() in item.lower():
                            found_files.append(item_path)
                    elif os.path.isdir(item_path) and recursive:
                        search_directory(item_path)
            except PermissionError:
                pass  # 跳过无权限访问的目录
        
        search_directory(directory)
        
        if not found_files:
            return f"No files found matching pattern '{pattern}' in '{directory}'"
        
        result = f"Found {len(found_files)} file(s) matching '{pattern}':\n\n"
        for file_path in sorted(found_files):
            try:
                size = os.path.getsize(file_path)
                result += f"📄 {file_path} ({size} bytes)\n"
            except:
                result += f"📄 {file_path}\n"
        
        return result
    
    except Exception as e:
        return f"Error searching files: {str(e)}"

@register_tool(
    name="get_current_directory",
    description="获取当前工作目录",
    parameters={},
    required=[]
)
def get_current_directory():
    """获取当前工作目录"""
    try:
        current_dir = os.getcwd()
        return f"Current working directory: {current_dir}"
    except Exception as e:
        return f"Error getting current directory: {str(e)}"

@register_tool(
    name="change_directory",
    description="改变当前工作目录",
    parameters={
        "path": {"type": "string", "description": "新的工作目录路径"}
    },
    required=["path"]
)
def change_directory(path):
    """改变当前工作目录"""
    try:
        if not os.path.exists(path):
            return f"Error: Directory '{path}' not found"
        
        if not os.path.isdir(path):
            return f"Error: '{path}' is not a directory"
        
        old_dir = os.getcwd()
        os.chdir(path)
        new_dir = os.getcwd()
        
        return f"Changed directory from '{old_dir}' to '{new_dir}'"
    
    except Exception as e:
        return f"Error changing directory: {str(e)}"

@register_tool(
    name="create_directory",
    description="创建新目录",
    parameters={
        "path": {"type": "string", "description": "要创建的目录路径"},
        "recursive": {"type": "boolean", "description": "是否递归创建父目录，默认为False"}
    },
    required=["path"]
)
def create_directory(path, recursive=False):
    """创建新目录"""
    try:
        if os.path.exists(path):
            return f"Directory '{path}' already exists"
        
        if recursive:
            os.makedirs(path)
        else:
            os.mkdir(path)
        
        return f"Successfully created directory '{path}'"
    
    except Exception as e:
        return f"Error creating directory: {str(e)}"

@register_tool(
    name="remove_directory",
    description="删除空目录",
    parameters={
        "path": {"type": "string", "description": "要删除的目录路径"}
    },
    required=["path"]
)
def remove_directory(path):
    """删除空目录"""
    try:
        if not os.path.exists(path):
            return f"Error: Directory '{path}' not found"
        
        if not os.path.isdir(path):
            return f"Error: '{path}' is not a directory"
        
        if os.listdir(path):
            return f"Error: Directory '{path}' is not empty"
        
        os.rmdir(path)
        return f"Successfully removed directory '{path}'"
    
    except Exception as e:
        return f"Error removing directory: {str(e)}"

@register_tool(
    name="get_directory_size",
    description="计算目录的总大小",
    parameters={
        "path": {"type": "string", "description": "要计算的目录路径"}
    },
    required=["path"]
)
def get_directory_size(path):
    """计算目录的总大小"""
    try:
        if not os.path.exists(path):
            return f"Error: Directory '{path}' not found"
        
        if not os.path.isdir(path):
            return f"Error: '{path}' is not a directory"
        
        total_size = 0
        file_count = 0
        dir_count = 0
        
        def calculate_size(current_path):
            nonlocal total_size, file_count, dir_count
            
            try:
                for item in os.listdir(current_path):
                    item_path = os.path.join(current_path, item)
                    
                    if os.path.isfile(item_path):
                        total_size += os.path.getsize(item_path)
                        file_count += 1
                    elif os.path.isdir(item_path):
                        dir_count += 1
                        calculate_size(item_path)
            except PermissionError:
                pass  # 跳过无权限访问的文件/目录
        
        calculate_size(path)
        
        # 格式化大小
        if total_size < 1024:
            size_str = f"{total_size} bytes"
        elif total_size < 1024 * 1024:
            size_str = f"{total_size / 1024:.2f} KB"
        else:
            size_str = f"{total_size / (1024 * 1024):.2f} MB"
        
        result = f"Directory size for '{path}':\n"
        result += f"  Total size: {size_str}\n"
        result += f"  Files: {file_count}\n"
        result += f"  Subdirectories: {dir_count}"
        
        return result
    
    except Exception as e:
        return f"Error calculating directory size: {str(e)}"