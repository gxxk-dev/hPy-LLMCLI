import os

try:
    import yaml
except ImportError:
    print("Warning: yaml module not found. Please install with: import mip; mip.install('pyyaml')")
    yaml = None

class Config:
    """配置管理类"""
    
    def __init__(self, config_file="config.yaml"):
        self.config_file = config_file
        self.config = {}
        self.default_config = self._get_default_config()
        self.load_config()
    
    def _get_default_config(self):
        """获取默认配置"""
        return {
            "llm": {
                "api_base": "https://api.openai.com/v1",
                "api_key": "your-api-key-here",
                "model": "gpt-3.5-turbo",
                "max_tokens": 2048,
                "temperature": 0.7,
                "timeout": 30,
                "stream": False,
                "max_retries": 3,
                "retry_delay": 1
            },
            "tools": {
                "enabled": True,
                "tools_dir": "lib/hPy-LLMCLI/tools",
                "enabled_tools": [],
                "disabled_tools": [],
                "execution_timeout": 10
            },
            "logging": {
                "level": "INFO",
                "console": True,
                "file": False,
                "log_file": "hPy-LLMCLI.log",
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
            },
            "system": {
                "encoding": "utf-8",
                "work_dir": ".",
                "max_file_size": 1024
            }
        }
    
    def load_config(self):
        """加载配置文件"""
        if os.path.exists(self.config_file):
            try:
                if yaml:
                    with open(self.config_file, 'r', encoding='utf-8') as f:
                        loaded_config = yaml.safe_load(f)
                        if loaded_config:
                            self.config = self._merge_config(self.default_config, loaded_config)
                        else:
                            self.config = self.default_config.copy()
                else:
                    # Fallback: 尝试简单解析 YAML
                    self.config = self._parse_simple_yaml(self.config_file)
            except Exception as e:
                print(f"Error loading config file: {e}")
                self.config = self.default_config.copy()
        else:
            print(f"Config file '{self.config_file}' not found, using defaults")
            self.config = self.default_config.copy()
    
    def _parse_simple_yaml(self, filename):
        """简单的 YAML 解析器（备用方案）"""
        config = self.default_config.copy()
        current_section = None
        
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue
                    
                    if line.endswith(':') and not line.startswith(' '):
                        # 顶级节
                        current_section = line[:-1]
                        if current_section not in config:
                            config[current_section] = {}
                    elif ':' in line and current_section:
                        # 键值对
                        parts = line.split(':', 1)
                        if len(parts) == 2:
                            key = parts[0].strip()
                            value = parts[1].strip().strip('"\'')
                            
                            # 类型转换
                            if value.lower() == 'true':
                                value = True
                            elif value.lower() == 'false':
                                value = False
                            elif value.isdigit():
                                value = int(value)
                            elif self._is_float(value):
                                value = float(value)
                            
                            config[current_section][key] = value
        except Exception as e:
            print(f"Error parsing YAML file: {e}")
        
        return config
    
    def _is_float(self, s):
        """检查字符串是否为浮点数"""
        try:
            float(s)
            return '.' in s
        except ValueError:
            return False
    
    def _merge_config(self, default, loaded):
        """合并配置"""
        merged = default.copy()
        for key, value in loaded.items():
            if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
                merged[key].update(value)
            else:
                merged[key] = value
        return merged
    
    def get(self, key, default=None):
        """获取配置值"""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key, value):
        """设置配置值"""
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
    
    def save_config(self):
        """保存配置到文件"""
        try:
            if yaml:
                with open(self.config_file, 'w', encoding='utf-8') as f:
                    yaml.safe_dump(self.config, f, default_flow_style=False, allow_unicode=True)
            else:
                # 简单格式保存
                self._save_simple_yaml()
            print(f"Configuration saved to {self.config_file}")
        except Exception as e:
            print(f"Error saving config file: {e}")
    
    def _save_simple_yaml(self):
        """简单格式保存配置"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            f.write("# hPy-LLMCLI Configuration File\\n")
            for section, values in self.config.items():
                f.write(f"\\n{section}:\\n")
                if isinstance(values, dict):
                    for key, value in values.items():
                        if isinstance(value, str):
                            f.write(f"  {key}: \"{value}\"\\n")
                        else:
                            f.write(f"  {key}: {value}\\n")
                else:
                    f.write(f"  {values}\\n")
    
    def validate_config(self):
        """验证配置"""
        errors = []
        
        # 验证 LLM 配置
        api_key = self.get("llm.api_key")
        if not api_key or api_key == "your-api-key-here":
            errors.append("Invalid or missing API key")
        
        api_base = self.get("llm.api_base")
        if not api_base:
            errors.append("Missing API base URL")
        
        model = self.get("llm.model")
        if not model:
            errors.append("Missing model name")
        
        # 验证工具配置
        tools_dir = self.get("tools.tools_dir")
        if tools_dir and not os.path.exists(tools_dir):
            errors.append(f"Tools directory not found: {tools_dir}")
        
        return len(errors) == 0, errors
    
    def get_llm_config(self):
        """获取 LLM 配置"""
        return self.config.get("llm", {})
    
    def get_tools_config(self):
        """获取工具配置"""
        return self.config.get("tools", {})
    
    def get_logging_config(self):
        """获取日志配置"""
        return self.config.get("logging", {})
    
    def get_system_config(self):
        """获取系统配置"""
        return self.config.get("system", {})
    
    def print_config(self):
        """打印当前配置"""
        print("Current Configuration:")
        print("=" * 50)
        for section, values in self.config.items():
            print(f"[{section}]")
            if isinstance(values, dict):
                for key, value in values.items():
                    # 隐藏敏感信息
                    if "key" in key.lower() or "token" in key.lower():
                        display_value = "*" * min(len(str(value)), 8) if value and str(value) != "your-api-key-here" else value
                    else:
                        display_value = value
                    print(f"  {key}: {display_value}")
            else:
                print(f"  {values}")
            print()

# 全局配置实例
config = None

def load_config(config_file="config.yaml"):
    """加载全局配置"""
    global config
    config = Config(config_file)
    return config

def get_config():
    """获取全局配置实例"""
    global config
    if config is None:
        config = load_config()
    return config