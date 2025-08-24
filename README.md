# hPy-LLMCLI 使用指南

欢迎使用 hPy-LLMCLI - 专为 MicroPython 设计的 LLM 客户端！

## 📋 项目结构

```
hPy-llmcli/
├── main.py                      # 主程序入口
├── config.yaml                  # 配置文件
├── package.json                 # MicroPython 包配置
├── lib/hPy-LLMCLI/             # 核心库
│   ├── entry.py                # 应用入口
│   ├── llm_client.py           # LLM API 客户端
│   ├── tool_manage.py          # 工具管理系统
│   ├── config.py               # 配置管理
│   ├── logger.py               # 日志系统
│   └── tools/                  # 工具目录（即插即用）
│       ├── file_operations.py  # 文件操作工具
│       ├── code_execution.py   # 代码执行工具
│       ├── directory_listing.py # 目录操作工具
│       └── text_processing.py  # 文本处理工具
└── examples/                   # 使用示例
    ├── basic_chat.py           # 基本聊天示例
    ├── tool_demo.py            # 工具演示
    └── coding_assistant.py     # 编程助手示例
```

## 🚀 快速开始

### 1. 安装依赖

```python
import mip
mip.install("pyyaml")    # YAML 配置文件支持
mip.install("logging")   # 日志记录支持
```

### 2. 配置 API

编辑 `config.yaml` 文件，设置你的 LLM API 配置：

```yaml
llm:
  api_base: "https://api.openai.com/v1"
  api_key: "your-api-key-here"  # 替换为实际的 API Key
  model: "gpt-3.5-turbo"
```

### 3. 运行程序

```bash
python main.py
```

## 💡 核心特性

### 🔌 即插即用工具系统

只需在 `lib/hPy-LLMCLI/tools/` 目录下创建新的 `.py` 文件，使用装饰器注册工具：

```python
from tool_manage import register_tool

@register_tool(
    name="my_custom_tool",
    description="我的自定义工具",
    parameters={
        "input": {"type": "string", "description": "输入参数"}
    },
    required=["input"]
)
def my_custom_tool(input):
    return f"处理结果: {input}"
```

### 📊 内置工具集

- **文件操作**: 读取、写入、删除文件
- **代码执行**: 执行 Python 代码并查看结果
- **目录管理**: 浏览、搜索、管理文件夹
- **文本处理**: 文本统计、格式化、搜索替换

### 🤖 智能助手

支持完整的对话历史和工具调用，LLM 可以：
- 自动选择合适的工具
- 执行多步骤任务
- 提供编程建议和代码示例
- 帮助调试和优化代码

## 📚 使用示例

### 基本聊天

```python
from examples.basic_chat import basic_chat_example
basic_chat_example()
```

### 工具演示

```python
from examples.tool_demo import demo_direct_tool_calls
demo_direct_tool_calls()
```

### 编程助手

```python
from examples.coding_assistant import demo_coding_tasks
demo_coding_tasks()
```

## 🛠️ 命令列表

在交互模式下可用的命令：

- `help` - 显示帮助信息
- `tools` - 列出所有可用工具
- `config` - 显示当前配置
- `test` - 测试 API 连接
- `info` - 显示系统信息
- `clear` - 清空对话历史
- `quit` - 退出程序

## ⚙️ 配置选项

### LLM 配置
```yaml
llm:
  api_base: "https://api.openai.com/v1"
  api_key: "your-api-key"
  model: "gpt-3.5-turbo"
  max_tokens: 2048
  temperature: 0.7
  timeout: 30
  max_retries: 3
```

### 工具配置
```yaml
tools:
  enabled: true
  tools_dir: "lib/hPy-LLMCLI/tools"
  enabled_tools: []      # 启用的工具列表（空表示全部启用）
  disabled_tools: []     # 禁用的工具列表
  execution_timeout: 10  # 工具执行超时时间
```

### 日志配置
```yaml
logging:
  level: "INFO"          # DEBUG, INFO, WARNING, ERROR
  console: true          # 控制台输出
  file: false           # 文件输出
  log_file: "hPy-LLMCLI.log"
```

## 🔧 自定义工具开发

### 工具定义规范

```python
@register_tool(
    name="工具名称",           # 必需：工具的唯一标识
    description="工具描述",    # 必需：告诉 LLM 这个工具的作用
    parameters={              # 可选：工具参数定义
        "param1": {
            "type": "string",
            "description": "参数1的描述"
        },
        "param2": {
            "type": "integer", 
            "description": "参数2的描述"
        }
    },
    required=["param1"]       # 可选：必需参数列表
)
def my_tool_function(param1, param2=None):
    # 工具实现
    return "工具执行结果"
```

### 支持的参数类型

- `string` - 字符串
- `integer` - 整数
- `number` - 数字（整数或浮点数）
- `boolean` - 布尔值
- `array` - 数组/列表
- `object` - 对象/字典

### 最佳实践

1. **错误处理**: 使用 try-except 捕获异常
2. **参数验证**: 检查输入参数的有效性
3. **返回格式**: 返回清晰、结构化的结果
4. **文档说明**: 提供详细的描述和示例

## 🐛 故障排除

### 常见问题

1. **API 密钥错误**
   - 检查 `config.yaml` 中的 API 密钥是否正确
   - 确保 API 密钥有足够的权限

2. **工具未加载**
   - 检查工具文件是否在正确的目录下
   - 确保工具函数使用了 `@register_tool` 装饰器

3. **依赖缺失**
   - 运行时会提示缺失的依赖
   - 使用 `import mip; mip.install('package_name')` 安装

4. **连接超时**
   - 检查网络连接
   - 调整 `config.yaml` 中的 `timeout` 设置

### 调试模式

设置日志级别为 DEBUG 以获取详细信息：

```yaml
logging:
  level: "DEBUG"
  console: true
```

## 🤝 贡献指南

欢迎为 hPy-LLMCLI 贡献代码和工具！

1. 在 `tools/` 目录下创建新工具
2. 遵循工具定义规范
3. 添加使用示例
4. 更新文档

## 📄 许可证

本项目采用 MIT 许可证。详见 `LICENSE` 文件。

---

**快乐编程！** 🐍✨