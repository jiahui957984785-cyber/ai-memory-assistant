"""
AI记忆缓存系统 - 核心实现
支持fakeredis（本地演示）和真实Redis
"""

import json
import sys
import io

# Windows控制台UTF-8支持
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

import hashlib
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple

# 导入Redis库
import fakeredis
import redis as redis_lib

class RedisMemory:
    """AI对话记忆缓存类"""
    
    def __init__(
        self,
        user_id: str,
        host: str = "localhost",
        port: int = 6379,
        password: Optional[str] = None,
        use_fake: bool = False,
        max_history: int = 20,
        ttl_hours: int = 24
    ):
        """
        初始化记忆系统
        
        Args:
            user_id: 用户唯一标识
            host: Redis主机地址
            port: Redis端口
            password: Redis密码
            use_fake: 是否使用fakeredis（本地演示模式）
            max_history: 最大对话历史条数
            ttl_hours: 数据过期时间（小时）
        """
        self.user_id = user_id
        self.max_history = max_history
        self.ttl_seconds = ttl_hours * 3600
        
        # 初始化Redis连接
        if use_fake:
            print("[RedisMemory] 使用 Fakeredis（本地演示模式）")
            self.redis = fakeredis.FakeRedis(decode_responses=True)
        else:
            print(f"[RedisMemory] 连接真实Redis: {host}:{port}")
            self.redis = redis_lib.Redis(
                host=host,
                port=port,
                password=password,
                decode_responses=True
            )
        
        # Key前缀
        self.key_history = f"memory:{user_id}:history"
        self.key_facts = f"memory:{user_id}:facts"
        self.key_profile = f"memory:{user_id}:profile"
        self.key_session = f"memory:{user_id}:session"
        
        # 初始化会话
        self._init_session()
    
    def _init_session(self):
        """初始化或恢复会话"""
        session_id = self.redis.get(self.key_session)
        if not session_id:
            session_id = hashlib.md5(
                f"{self.user_id}:{datetime.now().isoformat()}".encode()
            ).hexdigest()[:12]
            self.redis.set(self.key_session, session_id)
            print(f"[RedisMemory] 新会话创建: {session_id}")
        else:
            print(f"[RedisMemory] 会话恢复: {session_id}")
    
    def add_message(self, role: str, content: str) -> None:
        """
        添加对话消息到记忆
        
        Args:
            role: 角色 ('user' 或 'assistant')
            content: 消息内容
        """
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        
        # 存入List（左推右取，模拟队列）
        self.redis.lpush(self.key_history, json.dumps(message, ensure_ascii=False))
        
        # 保持最大长度
        self.redis.ltrim(self.key_history, 0, self.max_history - 1)
        
        # 设置过期时间
        self.redis.expire(self.key_history, self.ttl_seconds)
        
        print(f"[{role}] {content[:50]}{'...' if len(content) > 50 else ''}")
    
    def get_context(self, limit: int = 10) -> List[Dict]:
        """
        获取对话上下文
        
        Args:
            limit: 获取最近N条消息
            
        Returns:
            消息列表（时间正序）
        """
        # 获取所有历史
        raw_history = self.redis.lrange(self.key_history, 0, -1)
        
        # 解析并反转（lrange从旧到新）
        history = [json.loads(msg) for msg in reversed(raw_history)]
        
        return history[-limit:] if limit else history
    
    def get_formatted_context(self, limit: int = 10) -> str:
        """
        获取格式化的对话上下文（用于LLM）
        
        Returns:
            格式化字符串
        """
        history = self.get_context(limit)
        
        if not history:
            return "（暂无对话历史）"
        
        lines = []
        for msg in history:
            role_name = "用户" if msg["role"] == "user" else "AI"
            lines.append(f"{role_name}: {msg['content']}")
        
        return "\n".join(lines)
    
    def extract_and_save_facts(self, llm_func=None) -> Dict:
        """
        从对话历史中提取关键信息并保存
        
        Args:
            llm_func: 可选的LLM函数，用于智能提取
            
        Returns:
            提取的事实字典
        """
        history = self.get_context(limit=self.max_history)
        
        # 简单的规则提取（无LLM时使用）
        facts = {
            "user_name": None,
            "occupation": None,
            "interests": [],
            "preferences": [],
            "topics_discussed": set(),
            "last_updated": datetime.now().isoformat()
        }
        
        for msg in history:
            content = msg["content"].lower()
            
            # 提取姓名
            if "我叫" in content or "我是" in content:
                words = msg["content"].split()
                for i, w in enumerate(words):
                    if w in ["我叫", "我是"]:
                        if i + 1 < len(words):
                            name = words[i + 1].strip("，。！？")
                            if name and len(name) <= 10:
                                facts["user_name"] = name
            
            # 提取职业关键词
            occupations = ["iot", "嵌入式", "开发", "工程师", "程序员", "设计师"]
            for occ in occupations:
                if occ in content:
                    facts["occupation"] = occ
                    break
            
            # 提取兴趣话题
            interests = ["ai", "python", "物联网", "嵌入式", "学习", "记忆"]
            for interest in interests:
                if interest in content and interest not in facts["interests"]:
                    facts["interests"].append(interest)
        
        # 转换set为list
        facts["topics_discussed"] = list(facts["topics_discussed"])
        
        # 保存到Redis Hash
        self.redis.hset(self.key_facts, mapping={
            "user_name": facts.get("user_name") or "",
            "occupation": facts.get("occupation") or "",
            "interests": json.dumps(facts["interests"], ensure_ascii=False),
            "preferences": json.dumps(facts["preferences"], ensure_ascii=False),
            "topics": json.dumps(facts["topics_discussed"], ensure_ascii=False),
            "last_updated": facts["last_updated"]
        })
        
        self.redis.expire(self.key_facts, self.ttl_seconds * 7)  # 长期记忆保留更久
        
        print(f"[提取事实] {facts}")
        return facts
    
    def get_facts(self) -> Dict:
        """获取保存的事实信息"""
        facts = self.redis.hgetall(self.key_facts)
        
        if not facts:
            return {}
        
        # 解析JSON字段
        if facts.get("interests"):
            facts["interests"] = json.loads(facts["interests"])
        if facts.get("preferences"):
            facts["preferences"] = json.loads(facts["preferences"])
        if facts.get("topics"):
            facts["topics"] = json.loads(facts["topics"])
            
        return facts
    
    def build_prompt_with_memory(self, current_question: str) -> str:
        """
        构建带有记忆的完整Prompt
        
        Args:
            current_question: 当前问题
            
        Returns:
            完整的提示词
        """
        facts = self.get_facts()
        context = self.get_formatted_context(limit=5)
        
        # 构建记忆上下文
        memory_section = ""
        if facts:
            memory_section = "\n[已知的用户信息]\n"
            if facts.get("user_name"):
                memory_section += f"- 姓名: {facts['user_name']}\n"
            if facts.get("occupation"):
                memory_section += f"- 职业: {facts['occupation']}\n"
            if facts.get("interests"):
                memory_section += f"- 兴趣: {', '.join(facts['interests'])}\n"
        
        prompt = f"""[对话历史]
{memory_section}

[最近对话]
{context}

[当前问题]
用户: {current_question}
AI: """
        
        return prompt
    
    def clear_history(self) -> None:
        """清除对话历史"""
        self.redis.delete(self.key_history)
        print("[清除] 对话历史已清除")
    
    def get_memory_stats(self) -> Dict:
        """获取记忆统计信息"""
        return {
            "user_id": self.user_id,
            "history_count": self.redis.llen(self.key_history),
            "has_facts": self.redis.exists(self.key_facts) > 0,
            "session_id": self.redis.get(self.key_session),
            "ttl_remaining": self.redis.ttl(self.key_history)
        }
    
    def close(self):
        """关闭连接"""
        if hasattr(self.redis, 'close'):
            self.redis.close()
        print("[RedisMemory] 连接已关闭")


# 演示函数
def demo():
    """演示记忆系统"""
    print("=" * 60)
    print("AI记忆缓存系统演示")
    print("=" * 60)
    
    # 创建记忆实例
    memory = RedisMemory(user_id="demo_user", use_fake=True)
    
    # 模拟对话
    print("\n--- 模拟对话过程 ---\n")
    
    messages = [
        ("user", "你好，我叫张三"),
        ("assistant", "你好张三！很高兴认识你。有什么我可以帮你的吗？"),
        ("user", "我从事IoT嵌入式开发，主要用Python"),
        ("assistant", "Python在IoT领域很常用，特别是配合树莓派或者ESP32做项目。"),
        ("user", "是的，我最近在学习AI记忆系统的开发"),
        ("assistant", "AI记忆系统是个很棒的方向！涉及向量数据库、RAG等技术。"),
        ("user", "我想让AI能记住我们的对话历史"),
        ("assistant", "这个可以用Redis来实现，把对话历史存进去，每次查询时带上上下文。"),
    ]
    
    for role, content in messages:
        memory.add_message(role, content)
    
    # 获取上下文
    print("\n" + "-" * 60)
    print("--- 获取对话上下文 ---\n")
    context = memory.get_formatted_context()
    print(context)
    
    # 提取关键信息
    print("\n" + "-" * 60)
    print("--- 提取关键信息 ---\n")
    facts = memory.extract_and_save_facts()
    print(f"\n提取到的事实: {facts}")
    
    # 构建带记忆的Prompt
    print("\n" + "-" * 60)
    print("--- 构建带记忆的Prompt ---\n")
    prompt = memory.build_prompt_with_memory("你叫什么名字？")
    print(prompt)
    
    # 记忆统计
    print("\n" + "-" * 60)
    print("--- 记忆统计 ---")
    stats = memory.get_memory_stats()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    memory.close()
    
    print("\n" + "=" * 60)
    print("演示完成！")


if __name__ == "__main__":
    demo()
