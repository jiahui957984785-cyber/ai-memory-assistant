"""
向量数据库记忆系统 - ChromaDB实现
支持语义搜索的长期记忆
"""

import json
import sys
import io
import os

# Windows UTF-8支持
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
import chromadb
from chromadb.config import Settings


@dataclass
class MemoryItem:
    """记忆条目"""
    id: str
    content: str
    metadata: Dict
    timestamp: str
    
    def to_dict(self):
        return asdict(self)


class VectorMemory:
    """
    基于向量数据库的记忆系统
    
    特点：
    1. 语义搜索 - 不是关键词匹配，而是理解含义
    2. 长期存储 - 不依赖Redis过期
    3. 相似度检索 - 找到最相关的记忆
    """
    
    def __init__(
        self,
        user_id: str,
        persist_directory: str = "./chroma_db",
        collection_name: str = None
    ):
        """
        初始化向量记忆
        
        Args:
            user_id: 用户唯一标识
            persist_directory: 数据库持久化目录
            collection_name: 集合名称，默认用user_id
        """
        self.user_id = user_id
        self.persist_directory = persist_directory
        self.collection_name = collection_name or f"memory_{user_id}"
        
        # 确保目录存在
        os.makedirs(persist_directory, exist_ok=True)
        
        # 初始化ChromaDB客户端
        print(f"[VectorMemory] 初始化向量数据库...")
        self.client = chromadb.Client(Settings(
            persist_directory=persist_directory,
            anonymized_telemetry=False
        ))
        
        # 获取或创建集合
        try:
            self.collection = self.client.get_collection(name=self.collection_name)
            print(f"[VectorMemory] 加载已有集合: {self.collection_name}")
        except:
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"user_id": user_id}
            )
            print(f"[VectorMemory] 创建新集合: {self.collection_name}")
        
        # 统计
        self.count = self.collection.count()
        print(f"[VectorMemory] 当前记忆数量: {self.count}")
    
    def add_memory(
        self,
        content: str,
        metadata: Dict = None,
        memory_id: str = None
    ) -> str:
        """
        添加记忆
        
        Args:
            content: 记忆内容
            metadata: 元数据（用户信息、来源等）
            memory_id: 可选的记忆ID
            
        Returns:
            记忆ID
        """
        # 生成ID
        if not memory_id:
            memory_id = f"{self.user_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}_{hash(content) % 10000}"
        
        # 默认元数据
        if metadata is None:
            metadata = {}
        metadata.update({
            "user_id": self.user_id,
            "created_at": datetime.now().isoformat()
        })
        
        # 添加到向量数据库
        self.collection.add(
            documents=[content],
            metadatas=[metadata],
            ids=[memory_id]
        )
        
        self.count = self.collection.count()
        print(f"[VectorMemory] 添加记忆: {content[:50]}...")
        
        return memory_id
    
    def search(
        self,
        query: str,
        n_results: int = 5,
        where: Dict = None
    ) -> List[Dict]:
        """
        语义搜索记忆
        
        Args:
            query: 搜索查询（自然语言）
            n_results: 返回数量
            where: 元数据过滤条件
            
        Returns:
            匹配的记忆列表
        """
        print(f"[VectorMemory] 搜索: {query}")
        
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results,
            where=where
        )
        
        memories = []
        if results["documents"]:
            for i, doc in enumerate(results["documents"][0]):
                memory = {
                    "id": results["ids"][0][i],
                    "content": doc,
                    "metadata": results["metadatas"][0][i],
                    "distance": results["distances"][0][i] if "distances" in results else 0
                }
                memories.append(memory)
        
        print(f"[VectorMemory] 找到 {len(memories)} 条相关记忆")
        return memories
    
    def get_recent(self, limit: int = 10) -> List[Dict]:
        """获取最近的记忆"""
        # 获取所有，按时间排序
        all_data = self.collection.get()
        
        memories = []
        for i, doc in enumerate(all_data["documents"]):
            memories.append({
                "id": all_data["ids"][i],
                "content": doc,
                "metadata": all_data["metadatas"][i]
            })
        
        # 按时间排序（降序）
        memories.sort(
            key=lambda x: x["metadata"].get("created_at", ""),
            reverse=True
        )
        
        return memories[:limit]
    
    def delete_memory(self, memory_id: str) -> bool:
        """删除记忆"""
        try:
            self.collection.delete(ids=[memory_id])
            self.count = self.collection.count()
            print(f"[VectorMemory] 删除记忆: {memory_id}")
            return True
        except Exception as e:
            print(f"[VectorMemory] 删除失败: {e}")
            return False
    
    def build_context(self, query: str, limit: int = 5) -> str:
        """
        根据查询构建记忆上下文
        
        Returns:
            格式化的上下文字符串
        """
        memories = self.search(query, n_results=limit)
        
        if not memories:
            return ""
        
        lines = ["【相关记忆】"]
        for m in memories:
            content = m["content"]
            # 截断过长内容
            if len(content) > 200:
                content = content[:200] + "..."
            lines.append(f"- {content}")
        
        return "\n".join(lines)


# ============================================
# 演示
# ============================================

def demo():
    """向量记忆系统演示"""
    
    print("=" * 70)
    print("向量数据库记忆系统演示")
    print("=" * 70)
    
    # 创建记忆系统
    memory = VectorMemory(
        user_id="demo_user",
        persist_directory="./demo_chroma_db"
    )
    
    # 添加一些记忆
    print("\n--- 添加记忆 ---\n")
    
    memories_to_add = [
        ("用户叫张三，是一名IoT嵌入式开发工程师",
         {"type": "user_info", "category": "profile"}),
        
        ("用户正在学习Python的Redis缓存技术",
         {"type": "learning", "category": "python"}),
        
        ("用户对AI人工智能和机器学习很感兴趣",
         {"type": "interest", "category": "ai"}),
        
        ("用户的项目包括ESP32传感器数据采集",
         {"type": "project", "category": "iot"}),
        
        ("用户想要构建一个带记忆的Telegram智能助手",
         {"type": "goal", "category": "project"}),
    ]
    
    for content, metadata in memories_to_add:
        memory.add_memory(content, metadata)
    
    # 语义搜索
    print("\n--- 语义搜索测试 ---\n")
    
    queries = [
        "用户叫什么名字？",
        "关于Python编程",
        "用户做的IoT项目",
        "用户的兴趣爱好",
        "用户想做什么项目"
    ]
    
    for query in queries:
        print(f"\n查询: {query}")
        results = memory.search(query, n_results=2)
        for r in results:
            print(f"  → {r['content'][:60]}...")
    
    # 构建上下文
    print("\n--- 构建上下文 ---\n")
    
    query = "用户的AI学习"
    context = memory.build_context(query, limit=3)
    print(f"为查询 '{query}' 构建的上下文:")
    print(context)
    
    # 统计
    print("\n--- 统计信息 ---")
    print(f"总记忆数量: {memory.count}")
    
    print("\n" + "=" * 70)
    print("演示完成！")
    print("=" * 70)


if __name__ == "__main__":
    demo()
