import time
import sys

try:
    import logging
except ImportError:
    print("Warning: logging module not found. Please install with: import mip; mip.install('logging')")
    logging = None

# 日志级别映射
LOG_LEVELS = {
    'DEBUG': 10,
    'INFO': 20,
    'WARNING': 30,
    'WARN': 30,
    'ERROR': 40,
    'CRITICAL': 50
}

class SimpleLogger:
    """简单的日志记录器（logging 模块不可用时的备用方案）"""
    
    def __init__(self, name="hPy-LLMCLI", level="INFO", console=True, 
                 file=False, log_file="hPy-LLMCLI.log"):
        self.name = name
        self.level = LOG_LEVELS.get(level.upper(), 20)
        self.console = console
        self.file = file
        self.log_file = log_file
        self.format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    def _should_log(self, level):
        """检查是否应该记录此级别的日志"""
        return LOG_LEVELS.get(level.upper(), 20) >= self.level
    
    def _format_message(self, level, message):
        """格式化日志消息"""
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        return f"{timestamp} - {self.name} - {level} - {message}"
    
    def _write_log(self, level, message):
        """写入日志"""
        if not self._should_log(level):
            return
        
        formatted_msg = self._format_message(level, message)
        
        if self.console:
            print(formatted_msg)
        
        if self.file and self.log_file:
            try:
                with open(self.log_file, 'a', encoding='utf-8') as f:
                    f.write(formatted_msg + "\\n")
            except Exception as e:
                print(f"Failed to write to log file: {e}")
    
    def debug(self, message):
        """记录调试信息"""
        self._write_log("DEBUG", message)
    
    def info(self, message):
        """记录信息"""
        self._write_log("INFO", message)
    
    def warning(self, message):
        """记录警告"""
        self._write_log("WARNING", message)
    
    def warn(self, message):
        """记录警告（别名）"""
        self.warning(message)
    
    def error(self, message):
        """记录错误"""
        self._write_log("ERROR", message)
    
    def critical(self, message):
        """记录严重错误"""
        self._write_log("CRITICAL", message)
    
    def exception(self, message):
        """记录异常"""
        self._write_log("ERROR", f"{message} - Exception occurred")

class Logger:
    """日志管理器"""
    
    def __init__(self, name="hPy-LLMCLI", config=None):
        self.name = name
        self.config = config or {}
        self.logger = None
        self._setup_logger()
    
    def _setup_logger(self):
        """设置日志记录器"""
        level = self.config.get("level", "INFO").upper()
        console = self.config.get("console", True)
        file_logging = self.config.get("file", False)
        log_file = self.config.get("log_file", "hPy-LLMCLI.log")
        log_format = self.config.get("format", "%(asctime)s - %(name)s - %(levelname)s - %(message)s")
        
        if logging:
            # 使用标准 logging 模块
            self.logger = logging.getLogger(self.name)
            self.logger.setLevel(getattr(logging, level, logging.INFO))
            
            # 清除现有处理器
            self.logger.handlers = []
            
            # 控制台处理器
            if console:
                console_handler = logging.StreamHandler(sys.stdout)
                console_handler.setLevel(getattr(logging, level, logging.INFO))
                formatter = logging.Formatter(log_format)
                console_handler.setFormatter(formatter)
                self.logger.addHandler(console_handler)
            
            # 文件处理器
            if file_logging and log_file:
                try:
                    file_handler = logging.FileHandler(log_file, encoding='utf-8')
                    file_handler.setLevel(getattr(logging, level, logging.INFO))
                    formatter = logging.Formatter(log_format)
                    file_handler.setFormatter(formatter)
                    self.logger.addHandler(file_handler)
                except Exception as e:
                    print(f"Failed to setup file logging: {e}")
        else:
            # 使用简单日志记录器
            self.logger = SimpleLogger(
                name=self.name,
                level=level,
                console=console,
                file=file_logging,
                log_file=log_file
            )
    
    def debug(self, message):
        """记录调试信息"""
        self.logger.debug(message)
    
    def info(self, message):
        """记录信息"""
        self.logger.info(message)
    
    def warning(self, message):
        """记录警告"""
        self.logger.warning(message)
    
    def warn(self, message):
        """记录警告（别名）"""
        self.logger.warning(message)
    
    def error(self, message):
        """记录错误"""
        self.logger.error(message)
    
    def critical(self, message):
        """记录严重错误"""
        self.logger.critical(message)
    
    def exception(self, message):
        """记录异常"""
        if hasattr(self.logger, 'exception'):
            self.logger.exception(message)
        else:
            self.logger.error(f"{message} - Exception occurred")
    
    def set_level(self, level):
        """设置日志级别"""
        if logging:
            self.logger.setLevel(getattr(logging, level.upper(), logging.INFO))
        else:
            self.logger.level = LOG_LEVELS.get(level.upper(), 20)
    
    def add_handler(self, handler):
        """添加日志处理器"""
        if logging and hasattr(self.logger, 'addHandler'):
            self.logger.addHandler(handler)

# 全局日志记录器
logger = None

def setup_logger(name="hPy-LLMCLI", config=None):
    """设置全局日志记录器"""
    global logger
    logger = Logger(name, config)
    return logger

def get_logger(name=None):
    """获取日志记录器"""
    global logger
    if logger is None:
        logger = setup_logger()
    
    if name and name != logger.name:
        # 创建子日志记录器
        return Logger(name, logger.config)
    
    return logger

def log_tool_call(tool_name, arguments, result=None, error=None):
    """记录工具调用"""
    log = get_logger()
    
    if error:
        log.error(f"Tool '{tool_name}' failed: {error}")
        log.debug(f"Tool arguments: {arguments}")
    else:
        log.info(f"Tool '{tool_name}' called successfully")
        log.debug(f"Tool arguments: {arguments}")
        if result:
            log.debug(f"Tool result: {str(result)[:200]}...")

def log_llm_request(model, tokens_used=None, error=None):
    """记录 LLM 请求"""
    log = get_logger()
    
    if error:
        log.error(f"LLM request failed: {error}")
    else:
        message = f"LLM request successful (model: {model}"
        if tokens_used:
            message += f", tokens: {tokens_used}"
        message += ")"
        log.info(message)