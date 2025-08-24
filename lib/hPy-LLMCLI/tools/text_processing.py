import sys
import re
sys.path.append('../')
from tool_manage import register_tool

@register_tool(
    name="count_words",
    description="统计文本中的单词数量",
    parameters={
        "text": {"type": "string", "description": "要统计的文本"}
    },
    required=["text"]
)
def count_words(text):
    """统计文本中的单词数量"""
    try:
        # 简单的单词统计
        words = text.split()
        word_count = len(words)
        
        # 字符统计
        char_count = len(text)
        char_count_no_spaces = len(text.replace(' ', ''))
        
        # 行数统计
        lines = text.split('\n')
        line_count = len(lines)
        
        result = f"Text Statistics:\n"
        result += f"  Words: {word_count}\n"
        result += f"  Characters: {char_count}\n"
        result += f"  Characters (no spaces): {char_count_no_spaces}\n"
        result += f"  Lines: {line_count}"
        
        return result
    
    except Exception as e:
        return f"Error counting words: {str(e)}"

@register_tool(
    name="find_and_replace",
    description="在文本中查找并替换指定内容",
    parameters={
        "text": {"type": "string", "description": "原始文本"},
        "find": {"type": "string", "description": "要查找的文本"},
        "replace": {"type": "string", "description": "替换为的文本"},
        "case_sensitive": {"type": "boolean", "description": "是否区分大小写，默认为True"}
    },
    required=["text", "find", "replace"]
)
def find_and_replace(text, find, replace, case_sensitive=True):
    """在文本中查找并替换指定内容"""
    try:
        if case_sensitive:
            new_text = text.replace(find, replace)
            count = text.count(find)
        else:
            # 不区分大小写的替换
            pattern = re.compile(re.escape(find), re.IGNORECASE)
            new_text = pattern.sub(replace, text)
            count = len(pattern.findall(text))
        
        result = f"Find and Replace Results:\n"
        result += f"  Replacements made: {count}\n"
        result += f"  Original length: {len(text)}\n"
        result += f"  New length: {len(new_text)}\n\n"
        result += f"Modified text:\n{new_text}"
        
        return result
    
    except Exception as e:
        return f"Error in find and replace: {str(e)}"

@register_tool(
    name="extract_lines",
    description="从文本中提取指定行",
    parameters={
        "text": {"type": "string", "description": "源文本"},
        "start_line": {"type": "integer", "description": "起始行号（从1开始）"},
        "end_line": {"type": "integer", "description": "结束行号（可选，默认只提取起始行）"}
    },
    required=["text", "start_line"]
)
def extract_lines(text, start_line, end_line=None):
    """从文本中提取指定行"""
    try:
        lines = text.split('\n')
        total_lines = len(lines)
        
        if start_line < 1 or start_line > total_lines:
            return f"Error: Start line {start_line} is out of range (1-{total_lines})"
        
        if end_line is None:
            end_line = start_line
        
        if end_line < start_line or end_line > total_lines:
            return f"Error: End line {end_line} is invalid"
        
        # 转换为0基索引
        start_idx = start_line - 1
        end_idx = end_line
        
        extracted_lines = lines[start_idx:end_idx]
        
        result = f"Extracted lines {start_line}-{end_line}:\n"
        result += f"Total lines in text: {total_lines}\n\n"
        
        for i, line in enumerate(extracted_lines, start=start_line):
            result += f"{i:3d}: {line}\n"
        
        return result
    
    except Exception as e:
        return f"Error extracting lines: {str(e)}"

@register_tool(
    name="split_text",
    description="按指定分隔符分割文本",
    parameters={
        "text": {"type": "string", "description": "要分割的文本"},
        "separator": {"type": "string", "description": "分隔符，默认为换行符"},
        "max_splits": {"type": "integer", "description": "最大分割次数，默认为无限制"}
    },
    required=["text"]
)
def split_text(text, separator="\n", max_splits=None):
    """按指定分隔符分割文本"""
    try:
        if max_splits is None:
            parts = text.split(separator)
        else:
            parts = text.split(separator, max_splits)
        
        result = f"Text split by '{separator}':\n"
        result += f"Number of parts: {len(parts)}\n\n"
        
        for i, part in enumerate(parts, 1):
            # 限制每部分的显示长度
            display_part = part[:100] + "..." if len(part) > 100 else part
            result += f"Part {i} ({len(part)} chars): {repr(display_part)}\n"
        
        return result
    
    except Exception as e:
        return f"Error splitting text: {str(e)}"

@register_tool(
    name="join_text",
    description="用指定分隔符连接文本列表",
    parameters={
        "texts": {"type": "string", "description": "要连接的文本，用换行符分隔"},
        "separator": {"type": "string", "description": "连接分隔符，默认为空格"}
    },
    required=["texts"]
)
def join_text(texts, separator=" "):
    """用指定分隔符连接文本列表"""
    try:
        # 将输入文本按行分割作为列表
        text_list = texts.split('\n')
        
        joined_text = separator.join(text_list)
        
        result = f"Joined {len(text_list)} text parts with '{separator}':\n"
        result += f"Original parts: {len(text_list)}\n"
        result += f"Result length: {len(joined_text)}\n\n"
        result += f"Joined text:\n{joined_text}"
        
        return result
    
    except Exception as e:
        return f"Error joining text: {str(e)}"

@register_tool(
    name="format_text",
    description="格式化文本（大小写转换、去空格等）",
    parameters={
        "text": {"type": "string", "description": "要格式化的文本"},
        "operation": {"type": "string", "description": "格式化操作：upper, lower, title, strip, capitalize"}
    },
    required=["text", "operation"]
)
def format_text(text, operation):
    """格式化文本"""
    try:
        operations = {
            "upper": lambda t: t.upper(),
            "lower": lambda t: t.lower(),
            "title": lambda t: t.title(),
            "strip": lambda t: t.strip(),
            "capitalize": lambda t: t.capitalize()
        }
        
        if operation not in operations:
            available_ops = ", ".join(operations.keys())
            return f"Error: Unknown operation '{operation}'. Available operations: {available_ops}"
        
        formatted_text = operations[operation](text)
        
        result = f"Text formatted with '{operation}' operation:\n"
        result += f"Original length: {len(text)}\n"
        result += f"Formatted length: {len(formatted_text)}\n\n"
        result += f"Formatted text:\n{formatted_text}"
        
        return result
    
    except Exception as e:
        return f"Error formatting text: {str(e)}"

@register_tool(
    name="search_text",
    description="在文本中搜索匹配的内容",
    parameters={
        "text": {"type": "string", "description": "要搜索的文本"},
        "pattern": {"type": "string", "description": "搜索模式"},
        "case_sensitive": {"type": "boolean", "description": "是否区分大小写，默认为True"}
    },
    required=["text", "pattern"]
)
def search_text(text, pattern, case_sensitive=True):
    """在文本中搜索匹配的内容"""
    try:
        lines = text.split('\n')
        matches = []
        
        for line_num, line in enumerate(lines, 1):
            if case_sensitive:
                if pattern in line:
                    matches.append((line_num, line))
            else:
                if pattern.lower() in line.lower():
                    matches.append((line_num, line))
        
        if not matches:
            return f"No matches found for pattern '{pattern}'"
        
        result = f"Search results for '{pattern}':\n"
        result += f"Found {len(matches)} matches:\n\n"
        
        for line_num, line in matches[:20]:  # 限制显示前20个匹配
            result += f"Line {line_num}: {line}\n"
        
        if len(matches) > 20:
            result += f"\n... and {len(matches) - 20} more matches"
        
        return result
    
    except Exception as e:
        return f"Error searching text: {str(e)}"