"""
完整AI助手系统
整合：Redis短期记忆 + ChromaDB向量长期记忆 + LLM智能回复
"""

import json
import sys
import io
import os
from typing import Dict, List, Optional
from datetime import datetime

# Windows UTF-8支持
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# 尝试导入各组件
try:
    import fakeredis
    REDIS_AVAILABLE = True
except:
    REDIS_AVAILABLE = False

try:
    import chromadb
    CHROMA_AVAILABLE = True
except:
    CHROMA_AVAILABLE = False

try:
    import openai
    OPENAI_AVAILABLE = True
except:
    OPENAI_AVAILABLE = False


class UnifiedAIMemory:
    """
    统一AI记忆系统
    
    三层记忆架构：
    ┌─────────────────────────────────────┐
    │  LLM回复生成                         │
    ├─────────────────────────────────────┤
    │  Level 3: 向量记忆 (ChromaDB)         │ ← 长期语义记忆
    │  Level 2: 结构化事实 (Redis Hash)    │ ← 用户画像
    │  Level 1: 对话历史 (Redis List)       │ ← 短期上下文
    └─────────────────────────────────────┘
    """
    
    def __init__(
        self,
        user_id: str,
        # Redis配置
        use_redis: bool = True,
        redis_host: str = "localhost",
        redis_port: int = 6379,
        # ChromaDB配置
        use_chroma: bool = True,
        chroma_path: str = "./chroma_db",
        # LLM配置
        openai_api_key: str = None,
        model: str = "gpt-3.5-turbo"
    ):
        self.user_id = user_id
        self.model = model
        self.use_redis = use_redis and REDIS_AVAILABLE
        self.use_chroma = use_chroma and CHROMA_AVAILABLE
        
        print("=" * 60)
        print("统一AI记忆系统初始化")
        print("=" * 60)
        
        # ========== Level 1: Redis对话历史 ==========
        if self.use_redis:
            try:
                self.redis = fakeredis.FakeRedis(decode_responses=True)
                self.history_key = f"chat:{user_id}:history"
                print("[Level 1] Redis对话历史 - OK")
            except Exception as e:
                print(f"[Level 1] Redis初始化失败: {e}")
                self.redis = None
                self.use_redis = False
        else:
            self.redis = None
            self.in_memory_history = []
        
        # ========== Level 2: Redis结构化事实 ==========
        if self.use_redis:
            self.facts_key = f"chat:{user_id}:facts"
            self.profile_key = f"chat:{user_id}:profile"
            print("[Level 2] Redis结构化事实 - OK")
        
        # ========== Level 3: ChromaDB向量记忆 ==========
        if self.use_chroma:
            try:
                self.chroma_client = chromadb.Client(
                    chromadb.config.Settings(
                        persist_directory=chroma_path,
                        anonymized_telemetry=False
                    )
                )
                self.vector_collection = self.chroma_client.get_or_create_collection(
                    name=f"memory_{user_id}"
                )
                print("[Level 3] ChromaDB向量记忆 - OK")
            except Exception as e:
                print(f"[Level 3] ChromaDB初始化失败: {e}")
                self.chroma_client = None
                self.use_chroma = False
        
        # ========== LLM客户端 ==========
        if openai_api_key and OPENAI_AVAILABLE:
            self.llm = openai.OpenAI(api_key=openai_api_key)
            self.use_llm = True
            print(f"[LLM] OpenAI {model} - OK")
        else:
            self.llm = None
            self.use_llm = False
            print("[LLM] 模拟模式")
        
        print("=" * 60)
    
    # ==================== Level 1: 对话历史 ====================
    
    def add_to_history(self, role: str, content: str):
        """添加对话到历史"""
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        
        if self.use_redis and self.redis:
            self.redis.lpush(self.history_key, json.dumps(message))
            self.redis.ltrim(self.history_key, 0, 19)  # 保持20条
        else:
            self.in_memory_history.append(message)
    
    def get_recent_history(self, limit: int = 10) -> List[Dict]:
        """获取最近对话"""
        if self.use_redis and self.redis:
            raw = self.redis.lrange(self.history_key, 0, -1)
            history = [json.loads(m) for m in reversed(raw)]
        else:
            history = self.in_memory_history[-limit:]
        
        return history[-limit:] if limit else history
    
    # ==================== Level 2: 结构化事实 ====================
    
    def save_fact(self, key: str, value: str):
        """保存结构化事实"""
        if self.use_redis and self.redis:
            self.redis.hset(self.facts_key, key, value)
            print(f"[事实] {key} = {value}")
    
    def get_fact(self, key: str) -> Optional[str]:
        """获取事实"""
        if self.use_redis and self.redis:
            return self.redis.hget(self.facts_key, key)
        return None
    
    def extract_and_save_facts(self, text: str):
        """从文本中提取并保存关键事实"""
        text_lower = text.lower()
        
        # 提取姓名
        if ("我叫" in text or "我是" in text) and not self.get_fact("name"):
            words = text.split()
            for i, w in enumerate(words):
                if w in ["我叫", "我是"]:
                    if i + 1 < len(words):
                        name = words[i + 1].strip("，。！？、")
                        if name and 1 < len(name) <= 10:
                            self.save_fact("name", name)
                            break
        
        # 提取职业
        if not self.get_fact("occupation"):
            occupations = ["iot", "嵌入式", "开发", "工程师", "python", "程序员"]
            for occ in occupations:
                if occ in text_lower:
                    self.save_fact("occupation", occ)
                    break
        
        # 提取兴趣
        interests = ["python", "ai", "人工智能", "物联网", "机器学习", "编程"]
        current_interests = self.get_fact("interests") or ""
        for interest in interests:
            if interest in text_lower and interest not in current_interests:
                new_interests = current_interests + ("," if current_interests else "") + interest
                self.save_fact("interests", new_interests)
                current_interests = new_interests
    
    def get_all_facts(self) -> Dict:
        """获取所有事实"""
        if self.use_redis and self.redis:
            return self.redis.hgetall(self.facts_key)
        return {}
    
    # ==================== Level 3: 向量记忆 ====================
    
    def add_vector_memory(self, content: str, memory_type: str = "general"):
        """添加向量记忆"""
        if not self.use_chroma or not self.vector_collection:
            print(f"[向量记忆] (模拟) {content[:30]}...")
            return
        
        memory_id = f"{self.user_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        self.vector_collection.add(
            documents=[content],
            metadatas=[{
                "user_id": self.user_id,
                "type": memory_type,
                "created_at": datetime.now().isoformat()
            }],
            ids=[memory_id]
        )
        print(f"[向量记忆] 已存储: {content[:50]}...")
    
    def search_vector_memory(self, query: str, limit: int = 3) -> List[str]:
        """搜索向量记忆"""
        if not self.use_chroma or not self.vector_collection:
            return [f"[模拟记忆] 关于'{query}'的长期记忆"]
        
        results = self.vector_collection.query(
            query_texts=[query],
            n_results=limit
        )
        
        if results and results["documents"]:
            return results["documents"][0]
        return []
    
    # ==================== 上下文构建 ====================
    
    def build_context(self, current_query: str) -> str:
        """构建完整的上下文用于LLM"""
        parts = []
        
        # Level 1: 近期对话
        history = self.get_recent_history(limit=5)
        if history:
            parts.append("【近期对话】")
            for msg in history[-5:]:
                role = "用户" if msg["role"] == "user" else "AI"
                parts.append(f"{role}: {msg['content']}")
            parts.append("")
        
        # Level 2: 结构化事实
        facts = self.get_all_facts()
        if facts:
            parts.append("【用户信息】")
            if facts.get("name"):
                parts.append(f"姓名: {facts['name']}")
            if facts.get("occupation"):
                parts.append(f"职业: {facts['occupation']}")
            if facts.get("interests"):
                parts.append(f"兴趣: {facts['interests']}")
            parts.append("")
        
        # Level 3: 相关向量记忆
        relevant_memories = self.search_vector_memory(current_query, limit=2)
        if relevant_memories:
            parts.append("【相关记忆】")
            for mem in relevant_memories:
                parts.append(f"- {mem}")
            parts.append("")
        
        return "\n".join(parts)
    
    # ==================== AI回复生成 ====================
    
    def generate_response(self, user_message: str) -> str:
        """生成AI回复"""
        print(f"\n[处理] 用户: {user_message}")
        
        # 1. 提取并保存关键信息
        self.extract_and_save_facts(user_message)
        
        # 2. 添加到对话历史
        self.add_to_history("user", user_message)
        
        # 3. 构建上下文
        context = self.build_context(user_message)
        
        # 4. 生成回复
        if self.use_llm and self.llm:
            response = self.llm.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一个友好的AI助手。注意根据用户信息提供个性化回复。"},
                    {"role": "user", "content": f"上下文信息:\n{context}\n\n用户消息: {user_message}"}
                ],
                max_tokens=500,
                temperature=0.8
            )
            reply = response.choices[0].message.content
        else:
            # 模拟回复
            reply = self._simulate_response(user_message)
        
        # 5. 保存AI回复
        self.add_to_history("assistant", reply)
        
        # 6. 重要内容存入向量记忆
        if any(word in user_message.lower() for word in ["项目", "目标", "计划", "重要"]):
            self.add_vector_memory(user_message, memory_type="important")
        
        print(f"[回复] AI: {reply[:50]}...")
        return reply
    
    def _simulate_response(self, message: str) -> str:
        """模拟回复（无LLM时）"""
        facts = self.get_all_facts()
        
        # 姓名相关
        if "叫" in message and "名字" in message:
            name = facts.get("name", "朋友")
            return f"你叫{name}，我记得很清楚！"
        
        # 职业相关
        if "职业" in message or "工作" in message:
            occ = facts.get("occupation", "开发")
            return f"你是从事{occ}相关工作的，对吧？"
        
        # 兴趣相关
        if "兴趣" in message or "爱好" in message:
            interests = facts.get("interests", "学习和探索")
            return f"根据我的记忆，你对{interests}感兴趣。"
        
        # 简单回复
        if any(word in message for word in ["你好", "hi", "hello"]):
            name = facts.get("name", "")
            greeting = f"你好 {name}！" if name else "你好！"
            return greeting + "有什么我可以帮你的吗？"
        
        return f"收到你的消息：'{message[:30]}...'\n我已记住！请继续说。"
    
    # ==================== 统计 ====================
    
    def get_stats(self) -> Dict:
        """获取系统统计"""
        stats = {
            "user_id": self.user_id,
            "redis_available": self.use_redis,
            "chroma_available": self.use_chroma,
            "llm_available": self.use_llm
        }
        
        if self.use_redis and self.redis:
            stats["history_count"] = self.redis.llen(self.history_key)
            stats["facts_count"] = self.redis.hlen(self.facts_key)
        
        if self.use_chroma and self.vector_collection:
            stats["vector_memory_count"] = self.vector_collection.count()
        
        return stats
    
    def close(self):
        """关闭连接"""
        if self.use_redis and self.redis and hasattr(self.redis, 'close'):
            self.redis.close()
        print("[系统] 已关闭")


# ============================================
# 演示
# ============================================

def demo():
    """完整系统演示"""
    
    print("\n" + "=" * 70)
    print("  完整AI助手系统演示")
    print("  Redis短期记忆 + ChromaDB向量长期记忆")
    print("=" * 70)
    
    # 创建系统
    ai = UnifiedAIMemory(
        user_id="demo_user",
        use_redis=True,
        use_chroma=True,
        openai_api_key=None  # 不使用真实LLM
    )
    
    # 模拟对话流程
    print("\n" + "-" * 70)
    print("模拟对话流程")
    print("-" * 70)
    
    conversations = [
        "你好，我叫张三",
        "我从事IoT嵌入式开发工作",
        "我对Python编程和AI很感兴趣",
        "最近在学习如何构建AI记忆系统",
        "我叫张三，从事IoT开发，你叫什么名字？",
        "我之前说过我叫什么名字吗？",
        "我的工作是什么？"
    ]
    
    for user_msg in conversations:
        print()
        reply = ai.generate_response(user_msg)
        print(f"  → {reply}")
    
    # 显示记忆
    print("\n" + "-" * 70)
    print("记忆系统状态")
    print("-" * 70)
    
    stats = ai.get_stats()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    facts = ai.get_all_facts()
    if facts:
        print("\n已提取的事实:")
        for key, value in facts.items():
            print(f"  - {key}: {value}")
    
    ai.close()
    
    print("\n" + "=" * 70)
    print("演示完成！")
    print("=" * 70)


if __name__ == "__main__":
    demo()
