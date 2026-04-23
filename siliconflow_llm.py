"""
硅基流动 (SiliconFlow) 免费LLM集成
支持Qwen、Mistral等开源模型，国内访问速度快
官网: https://siliconflow.cn
"""

import requests
import json
import sys
import io
from typing import Optional

# Windows UTF-8支持
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')


class SiliconFlowLLM:
    """
    硅基流动API调用类
    API兼容OpenAI格式，但使用不同的base URL和API Key
    """
    
    def __init__(self, api_key: str, model: str = "Qwen/Qwen2.5-7B-Instruct"):
        """
        初始化
        
        Args:
            api_key: 硅基流动API Key
            model: 模型名称，默认使用Qwen2.5-7B（免费额度内可用）
                   其他可选: 
                   - Qwen/Qwen2.5-7B-Instruct
                   - Qwen/Qwen2.5-14B-Instruct
                   - THUDM/glm4-9b-chat
                   - mistralai/Mistral-7B-Instruct-v0.2
        """
        self.api_key = api_key
        self.model = model
        self.base_url = "https://api.siliconflow.cn/v1"
        self.connected = False
        
        print("=" * 60)
        print("硅基流动 (SiliconFlow) LLM 集成")
        print("=" * 60)
        
        # 测试连接
        if self._test_connection():
            self.connected = True
            print(f"[✓] 已连接: {model}")
        else:
            print("[✗] 连接失败，请检查API Key")
        
        print("=" * 60)
    
    def _test_connection(self) -> bool:
        """测试API连接"""
        try:
            response = requests.get(
                f"{self.base_url}/models",
                headers={"Authorization": f"Bearer {self.api_key}"},
                timeout=10
            )
            if response.status_code == 200:
                return True
            elif response.status_code == 401:
                print(f"[错误] API Key无效")
            else:
                print(f"[错误] 状态码: {response.status_code}")
            return False
        except Exception as e:
            print(f"[错误] {e}")
            return False
    
    def chat(self, message: str, system_prompt: str = None, temperature: float = 0.7) -> str:
        """
        发送对话请求
        
        Args:
            message: 用户消息
            system_prompt: 系统提示词
            temperature: 温度参数 (0-1)
        
        Returns:
            AI回复文本
        """
        url = f"{self.base_url}/chat/completions"
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": message})
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": 2000
        }
        
        try:
            response = requests.post(url, headers=headers, json=data, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                return result["choices"][0]["message"]["content"]
            elif response.status_code == 401:
                return "[错误] API Key无效"
            elif response.status_code == 402:
                return "[错误] 账户余额不足"
            elif response.status_code == 429:
                return "[错误] 请求过于频繁，请稍后重试"
            else:
                return f"[错误] 状态码: {response.status_code}, {response.text}"
                
        except requests.exceptions.Timeout:
            return "[错误] 请求超时，请检查网络"
        except Exception as e:
            return f"[错误] {e}"
    
    def chat_with_history(self, message: str, history: list, system_prompt: str = None) -> str:
        """
        带对话历史的聊天
        """
        url = f"{self.base_url}/chat/completions"
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        # 添加历史
        for h in history[-10:]:  # 最近10条
            messages.append({
                "role": h.get("role", "user"),
                "content": h.get("content", "")
            })
        
        messages.append({"role": "user", "content": message})
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 2000
        }
        
        try:
            response = requests.post(url, headers=headers, json=data, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                return result["choices"][0]["message"]["content"]
            else:
                return f"[错误] {response.status_code}: {response.text}"
                
        except Exception as e:
            return f"[错误] {e}"


def get_siliconflow_key():
    """
    获取硅基流动API Key
    如果已有配置则返回，否则返回None
    """
    try:
        from config import SILICONFLOW_API_KEY
        return SILICONFLOW_API_KEY if SILICONFLOW_API_KEY else None
    except:
        return None


def demo():
    """演示"""
    print("\n" + "=" * 70)
    print("  硅基流动 (SiliconFlow) 免费LLM演示")
    print("=" * 70)
    
    # 尝试从config读取API Key
    api_key = get_siliconflow_key()
    
    if not api_key:
        print("""
[提示] 还没有配置硅基流动API Key

获取步骤:
1. 访问 https://siliconflow.cn
2. 注册账号（支持微信登录）
3. 进入控制台 → API Keys
4. 创建一个新的API Key并复制

新用户福利:
- 注册送14元余额
- 每日签到送额度
- Qwen2.5-7B模型免费使用

免费模型推荐:
- Qwen/Qwen2.5-7B-Instruct (推荐，速度快)
- THUDM/glm4-9b-chat (清华模型)
""")
        print("演示模拟模式...\n")
        
        # 模拟演示
        questions = [
            "你好，请介绍一下你自己",
            "我从事IoT嵌入式开发工作",
            "Python和C语言哪个更适合嵌入式？"
        ]
        
        for q in questions:
            print(f"用户: {q}")
            print(f"AI: [模拟回复] 关于'{q}'的智能回答...")
            print()
        
        print("配置API Key后即可使用真实LLM！")
        return
    
    # 使用真实API
    llm = SiliconFlowLLM(api_key)
    
    if llm.connected:
        print("\n✓ API连接成功！开始对话测试...\n")
        
        questions = [
            "你好，请用一句话介绍自己",
            "我叫张三，从事IoT开发，请记住",
            "我叫什么名字？"
        ]
        
        for q in questions:
            print(f"用户: {q}")
            reply = llm.chat(q, system_prompt="你是一个友好的AI助手。")
            print(f"AI: {reply}")
            print()


if __name__ == "__main__":
    demo()
