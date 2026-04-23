"""
OpenAI LLM 集成模块
支持真实的GPT-3.5/GPT-4对话
"""

import json
import sys
import io

# Windows UTF-8支持
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    print("需要安装OpenAI库: pip install openai")
    OPENAI_AVAILABLE = False

try:
    import fakeredis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False


class OpenAILLM:
    """OpenAI LLM对话系统"""
    
    def __init__(self, api_key: str = None, model: str = "gpt-3.5-turbo"):
        self.model = model
        self.client = None
        self.use_real_llm = False
        
        print("=" * 60)
        print("OpenAI LLM 集成系统")
        print("=" * 60)
        
        if api_key and OPENAI_AVAILABLE:
            try:
                self.client = OpenAI(api_key=api_key)
                # 测试连接
                self.client.models.list()
                self.use_real_llm = True
                print(f"[LLM] OpenAI {model} - 已连接")
            except Exception as e:
                print(f"[LLM] OpenAI连接失败: {e}")
                print("[LLM] 将使用模拟模式")
        else:
            print("[LLM] 未提供API Key，使用模拟模式")
        
        print("=" * 60)
        
        # 初始化记忆系统
        if REDIS_AVAILABLE:
            self.redis = fakeredis.FakeRedis(decode_responses=True)
            print("[记忆] Redis - 已连接")
        else:
            self.redis = None
            print("[记忆] Redis - 不可用")
    
    def chat(self, message: str, system_prompt: str = None) -> str:
        """发送消息并获取回复"""
        
        if not system_prompt:
            system_prompt = """你是一个友好的AI助手，名字叫小智。
你可以记住用户告诉你的信息，并在对话中自然地使用这些信息。
回答要简洁、有帮助、友好。"""
        
        if self.use_real_llm and self.client:
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": message}
                    ],
                    max_tokens=500,
                    temperature=0.8
                )
                return response.choices[0].message.content
            except Exception as e:
                return f"[LLM错误] {e}"
        else:
            return self._simulate_response(message)
    
    def chat_with_context(self, message: str, history: list = None, user_info: dict = None) -> str:
        """带上下文的对话"""
        
        system_prompt = """你是一个友好的AI助手。
记住用户告诉你的个人信息，并在回复中自然使用。
回答要简洁、有帮助。"""
        
        if user_info:
            info_parts = [f"- {k}: {v}" for k, v in user_info.items() if v]
            if info_parts:
                system_prompt += f"\n\n已知信息:\n" + "\n".join(info_parts)
        
        messages = [{"role": "system", "content": system_prompt}]
        
        if history:
            for h in history[-10:]:  # 最近10条
                messages.append({"role": h.get("role", "user"), "content": h.get("content", "")})
        
        messages.append({"role": "user", "content": message})
        
        if self.use_real_llm and self.client:
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=500,
                    temperature=0.8
                )
                return response.choices[0].message.content
            except Exception as e:
                return f"[LLM错误] {e}"
        else:
            return self._simulate_response(message)
    
    def _simulate_response(self, message: str) -> str:
        """模拟回复"""
        msg_lower = message.lower()
        
        if any(g in msg_lower for g in ["你好", "hi", "hello", "嗨"]):
            return "你好！我是AI助手，有什么我可以帮你的吗？"
        
        if "名字" in message or "叫什么" in message:
            return "我叫小智，是一个AI助手！我可以帮你回答问题、聊天、学习知识。"
        
        if "能做什么" in message or "功能" in message:
            return """我可以帮你：
1. 聊天对话，记住你说的话
2. 回答问题，解释概念
3. 写代码、调试程序
4. 分析数据，提供建议
5. 学习新知识

有什么想聊的吗？"""
        
        return f"收到！你说：'{message[:50]}...' \n\n这是模拟回复，填入OpenAI API Key后我就能给你真实回答了。"
    
    def extract_info(self, text: str) -> dict:
        """从文本中提取信息"""
        info = {}
        
        if "我叫" in text:
            parts = text.split("我叫")
            if len(parts) > 1:
                name = parts[1].split()[0].strip("，,。. ")
                if name:
                    info["name"] = name
        
        if "职业" in text or "工作" in text:
            occupations = ["IoT", "嵌入式", "Python开发", "程序员", "工程师"]
            for occ in occupations:
                if occ.lower() in text.lower():
                    info["occupation"] = occ
                    break
        
        return info


def test_with_real_api():
    """测试真实API调用"""
    
    # 读取配置
    try:
        from config import OPENAI_API_KEY, MODEL
    except:
        OPENAI_API_KEY = None
        MODEL = "gpt-3.5-turbo"
    
    print("\n" + "=" * 70)
    print("  OpenAI LLM 真实测试")
    print("=" * 70)
    
    llm = OpenAILLM(api_key=OPENAI_API_KEY, model=MODEL)
    
    if llm.use_real_llm:
        print("\n✓ API连接成功！正在测试真实对话...\n")
        
        # 测试对话
        questions = [
            "你好，请介绍一下你自己",
            "我从事IoT嵌入式开发工作，Python是我的主要语言",
            "请记住我叫张三",
            "我叫什么名字？",
            "基于我们之前的对话，你觉得我适合学习什么技术？"
        ]
        
        for q in questions:
            print(f"用户: {q}")
            answer = llm.chat_with_context(
                q,
                user_info={"occupation": "IoT开发", "language": "Python"}
            )
            print(f"AI: {answer}")
            print()
    else:
        print("\n⚠ 未配置API Key，请编辑 config.py 填入你的 OpenAI API Key")
        print("获取地址: https://platform.openai.com/api-keys\n")
        
        # 演示模拟模式
        print("模拟模式演示:")
        answer = llm.chat("你好，请介绍一下你自己")
        print(f"AI: {answer}")


if __name__ == "__main__":
    test_with_real_api()
