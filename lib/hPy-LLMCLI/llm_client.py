import requests
import json
import time
import gc

class LLMClient:
    """LLM API 客户端"""
    
    def __init__(self, api_key, api_base="https://api.openai.com/v1", 
                 model="gpt-3.5-turbo", timeout=30, max_retries=3):
        self.api_key = api_key
        self.api_base = api_base.rstrip('/')
        self.model = model
        self.timeout = timeout
        self.max_retries = max_retries
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "hPy-LLMCLI/1.0.0"
        }
    
    def _make_request(self, method, endpoint, data=None, stream=False):
        """发送 HTTP 请求"""
        url = f"{self.api_base}/{endpoint}"
        
        for attempt in range(self.max_retries):
            try:
                if method.upper() == "POST":
                    if data:
                        json_data = ujson.dumps(data)
                        response = urequests.post(
                            url, 
                            data=json_data,
                            headers=self.headers,
                            timeout=self.timeout
                        )
                    else:
                        response = urequests.post(
                            url,
                            headers=self.headers,
                            timeout=self.timeout
                        )
                elif method.upper() == "GET":
                    response = urequests.get(
                        url,
                        headers=self.headers,
                        timeout=self.timeout
                    )
                else:
                    raise ValueError(f"Unsupported HTTP method: {method}")
                
                # 检查响应状态
                if response.status_code == 200:
                    if stream:
                        return response
                    else:
                        result = response.json()
                        response.close()
                        return result
                else:
                    error_text = response.text
                    response.close()
                    
                    if response.status_code == 429:  # Rate limit
                        if attempt < self.max_retries - 1:
                            print(f"Rate limited, retrying in {2 ** attempt} seconds...")
                            time.sleep(2 ** attempt)
                            continue
                    
                    raise Exception(f"API Error {response.status_code}: {error_text}")
            
            except Exception as e:
                if attempt < self.max_retries - 1:
                    print(f"Request failed (attempt {attempt + 1}/{self.max_retries}): {e}")
                    time.sleep(1)
                    continue
                else:
                    raise e
        
        raise Exception(f"Request failed after {self.max_retries} attempts")
    
    def chat_completion(self, messages, tools=None, tool_choice="auto", 
                       temperature=0.7, max_tokens=2048, stream=False):
        """
        发送聊天完成请求
        
        Args:
            messages (list): 消息列表
            tools (list): 可用工具列表
            tool_choice (str): 工具选择策略
            temperature (float): 温度参数
            max_tokens (int): 最大 token 数
            stream (bool): 是否流式响应
            
        Returns:
            dict: API 响应
        """
        data = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": stream
        }
        
        if tools:
            data["tools"] = tools
            data["tool_choice"] = tool_choice
        
        try:
            response = self._make_request("POST", "chat/completions", data, stream)
            return response
        except Exception as e:
            return {"error": str(e)}
        finally:
            gc.collect()
    
    def stream_chat_completion(self, messages, tools=None, tool_choice="auto",
                             temperature=0.7, max_tokens=2048):
        """
        流式聊天完成请求
        
        Args:
            messages (list): 消息列表
            tools (list): 可用工具列表
            tool_choice (str): 工具选择策略
            temperature (float): 温度参数
            max_tokens (int): 最大 token 数
            
        Yields:
            dict: 流式响应数据块
        """
        data = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True
        }
        
        if tools:
            data["tools"] = tools
            data["tool_choice"] = tool_choice
        
        try:
            response = self._make_request("POST", "chat/completions", data, stream=True)
            
            for line in response.iter_lines():
                if line:
                    line = line.decode('utf-8')
                    if line.startswith('data: '):
                        data_str = line[6:]  # 移除 'data: ' 前缀
                        if data_str.strip() == '[DONE]':
                            break
                        
                        try:
                            chunk = ujson.loads(data_str)
                            yield chunk
                        except:
                            continue
        
        except Exception as e:
            yield {"error": str(e)}
        finally:
            try:
                response.close()
            except:
                pass
            gc.collect()
    
    def create_message(self, role, content):
        """创建消息对象"""
        return {"role": role, "content": content}
    
    def create_tool_message(self, tool_call_id, content):
        """创建工具调用结果消息"""
        return {
            "role": "tool",
            "tool_call_id": tool_call_id,
            "content": content
        }
    
    def extract_tool_calls(self, response):
        """
        从响应中提取工具调用
        
        Args:
            response (dict): API 响应
            
        Returns:
            list: 工具调用列表
        """
        if "error" in response:
            return []
        
        try:
            message = response["choices"][0]["message"]
            return message.get("tool_calls", [])
        except (KeyError, IndexError):
            return []
    
    def get_response_content(self, response):
        """
        获取响应内容
        
        Args:
            response (dict): API 响应
            
        Returns:
            str: 响应内容
        """
        if "error" in response:
            return f"Error: {response['error']}"
        
        try:
            message = response["choices"][0]["message"]
            return message.get("content", "")
        except (KeyError, IndexError):
            return "No response content"
    
    def validate_config(self):
        """验证客户端配置"""
        if not self.api_key or self.api_key == "your-api-key-here":
            return False, "Invalid API key"
        
        if not self.api_base:
            return False, "Invalid API base URL"
        
        if not self.model:
            return False, "Invalid model name"
        
        return True, "Configuration is valid"
    
    def test_connection(self):
        """测试 API 连接"""
        try:
            test_messages = [
                {"role": "user", "content": "Hello, this is a connection test."}
            ]
            
            response = self.chat_completion(
                messages=test_messages,
                max_tokens=10,
                temperature=0
            )
            
            if "error" in response:
                return False, response["error"]
            
            return True, "Connection successful"
        
        except Exception as e:
            return False, str(e)