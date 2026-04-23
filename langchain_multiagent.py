"""
LangChain 多智能体系统演示
展示多个AI Agent协作处理复杂任务（简化版）
"""

import json
import sys
import io

# Windows UTF-8支持
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from typing import Dict, List, Optional
from dataclasses import dataclass, field
from enum import Enum


# ============================================
# 多智能体系统架构
# ============================================
#
#                    ┌─────────────────┐
#                    │   用户请求      │
#                    └────────┬────────┘
#                             │
#                    ┌────────▼────────┐
#                    │   调度Agent    │
#                    │  (Router)      │
#                    └────────┬────────┘
#              ┌───────────────┼───────────────┐
#              │               │               │
#     ┌────────▼────────┐ ┌────▼────┐ ┌────────▼────────┐
#     │   记忆Agent     │ │ 搜索Agent│ │  编程Agent     │
#     │  (Memory)       │ │ (Search) │ │  (Coding)     │
#     └─────────────────┘ └─────────┘ └─────────────────┘


# ============================================
# 1. 定义Agent基类
# ============================================

@dataclass
class Agent:
    """AI Agent基类"""
    name: str
    description: str
    specialty: List[str] = field(default_factory=list)
    
    def execute(self, task: str, context: Dict) -> str:
        """执行任务"""
        raise NotImplementedError


# ============================================
# 2. 实现各个Agent
# ============================================

class RouterAgent(Agent):
    """调度Agent - 分析任务类型"""
    
    def __init__(self):
        super().__init__(
            name="Router",
            description="任务调度专家",
            specialty=["任务分析", "路由分配"]
        )
    
    def execute(self, task: str, context: Dict) -> str:
        """分析任务，决定交给哪个Agent"""
        print(f"[Router] 分析任务: {task[:30]}...")
        
        # 规则判断（实际应该用LLM）
        if any(word in task for word in ["记得", "之前", "刚才", "历史", "说过", "名字"]):
            return "memory"
        elif any(word in task for word in ["搜索", "查找", "最新", "现在", "新闻"]):
            return "search"
        elif any(word in task for word in ["代码", "函数", "程序", "Python", "怎么写", "实现"]):
            return "coding"
        else:
            return "memory"
    
    def __str__(self):
        return f"{self.name}Agent"


class MemoryAgent(Agent):
    """记忆Agent - 处理上下文相关问题"""
    
    def __init__(self):
        super().__init__(
            name="Memory",
            description="记忆专家",
            specialty=["对话历史", "用户信息", "上下文理解"]
        )
    
    def execute(self, task: str, context: Dict) -> str:
        print(f"[Memory] 处理上下文任务...")
        
        # 模拟根据上下文回答
        if "名字" in task or "叫" in task:
            return "根据记忆，你叫张三，从事IoT嵌入式开发。"
        
        if "兴趣" in task or "爱好" in task:
            return "根据记忆，你对Python编程、AI和物联网感兴趣。"
        
        if "工作" in task or "职业" in task or "开发" in task:
            return "根据记忆，你从事IoT嵌入式开发工作，主要使用Python。"
        
        # 使用提供的上下文
        history = context.get("history", "")
        if history:
            return f"根据我们的对话历史：{history[:100]}... 关于你的问题，我能基于之前的讨论来回答。"
        
        return "我没有找到相关的记忆信息。请提供更多上下文。"


class SearchAgent(Agent):
    """搜索Agent - 提供实时信息"""
    
    def __init__(self):
        super().__init__(
            name="Search",
            description="搜索专家",
            specialty=["信息检索", "实时数据", "最新资讯"]
        )
    
    def execute(self, task: str, context: Dict) -> str:
        print(f"[Search] 搜索实时信息...")
        
        # 模拟搜索结果
        result = f"[实时搜索] 关于 '{task}':\n\n"
        result += "📊 最新资讯:\n"
        result += "- 2026年AI Agent成为企业主流架构\n"
        result += "- Redis 8.0稳定版已发布\n"
        result += "- Python 3.14带来性能提升30%\n"
        result += "- IoT边缘计算市场规模增长45%"
        
        return result


class CodingAgent(Agent):
    """编程Agent - 回答技术问题"""
    
    def __init__(self):
        super().__init__(
            name="Coding",
            description="编程专家",
            specialty=["Python", "代码优化", "架构设计"]
        )
    
    def execute(self, task: str, context: Dict) -> str:
        print(f"[Coding] 提供编程帮助...")
        
        # 根据任务生成代码示例
        if "redis" in task.lower() or "缓存" in task:
            return """
```python
# Redis 缓存示例
import redis

class CacheManager:
    def __init__(self):
        self.redis = redis.Redis(host='localhost', port=6379)
    
    def set_cache(self, key, value, expire=3600):
        self.redis.setex(key, expire, value)
    
    def get_cache(self, key):
        return self.redis.get(key)
```
"""
        
        if "列表" in task or "list" in task.lower():
            return """
```python
# Python列表操作
my_list = [1, 2, 2, 3, 3, 3]

# 去重
unique = list(set(my_list))

# 列表推导式
squares = [x**2 for x in range(10)]

# 过滤
evens = [x for x in my_list if x % 2 == 0]
```
"""
        
        if "内存" in task or "memory" in task.lower():
            return """
```python
# Python 内存管理示例
import gc

# 手动清理
gc.collect()

# 弱引用
import weakref
data = {'key': 'value'}
ref = weakref.ref(data)

# 上下文管理器
class MemoryManager:
    def __enter__(self):
        return self
    def __exit__(self, *args):
        # 清理资源
        pass
```
"""
        
        return "请告诉我具体的技术问题，我会给出代码示例和解释。"


class AggregatorAgent(Agent):
    """整合Agent - 汇总结果"""
    
    def __init__(self):
        super().__init__(
            name="Aggregator",
            description="结果整合专家",
            specialty=["结果汇总", "格式优化"]
        )
    
    def execute(self, task: str, context: Dict) -> str:
        print(f"[Aggregator] 整合最终结果...")
        
        result = context.get("result", "")
        source = context.get("source_agent", "unknown")
        
        return f"[{source}回答]\n\n{result}"


# ============================================
# 3. 多智能体系统
# ============================================

class MultiAgentSystem:
    """多智能体协作系统"""
    
    def __init__(self):
        # 初始化所有Agent
        self.router = RouterAgent()
        self.memory = MemoryAgent()
        self.search = SearchAgent()
        self.coding = CodingAgent()
        self.aggregator = AggregatorAgent()
        
        # Agent映射
        self.agents = {
            "memory": self.memory,
            "search": self.search,
            "coding": self.coding
        }
        
        print("=" * 60)
        print("多智能体系统初始化完成")
        print("=" * 60)
        print(f"可用Agent: {list(self.agents.keys())}")
        print()
    
    def process(self, task: str, context: Dict = None) -> str:
        """
        处理用户请求的完整流程
        
        1. Router分析任务
        2. 选择对应的Agent执行
        3. Aggregator整合结果
        """
        context = context or {}
        
        print("-" * 60)
        print(f"收到任务: {task}")
        print("-" * 60)
        
        # 步骤1: 路由
        target_agent = self.router.execute(task, context)
        print(f"  └─> 分配给: {target_agent}Agent")
        
        # 步骤2: 执行
        if target_agent in self.agents:
            result = self.agents[target_agent].execute(task, context)
        else:
            result = "无法处理该任务"
        
        print(f"  └─> {target_agent}Agent 完成")
        
        # 步骤3: 整合
        context["result"] = result
        context["source_agent"] = target_agent.capitalize()
        
        final_result = self.aggregator.execute(task, context)
        
        return final_result


# ============================================
# 4. 演示
# ============================================

def demo():
    """演示多智能体系统"""
    
    print("\n" + "=" * 70)
    print("  LangChain 多智能体系统演示")
    print("=" * 70)
    
    # 创建系统
    system = MultiAgentSystem()
    
    # 模拟上下文
    context = {
        "user_name": "张三",
        "occupation": "IoT嵌入式开发",
        "interests": ["Python", "AI", "物联网"],
        "history": """
- 用户说：你叫张三，从事IoT嵌入式开发
- 用户说：对Python和AI很感兴趣
- 用户说：正在学习AI记忆系统开发
        """.strip()
    }
    
    # 测试任务
    test_cases = [
        ("你叫什么名字？", "测试记忆Agent - 询问个人信息"),
        ("最近有什么AI新闻？", "测试搜索Agent - 查询实时信息"),
        ("Python列表去重怎么做？", "测试编程Agent - 代码问题"),
        ("Redis缓存怎么用？", "测试编程Agent - 技术实现"),
        ("我们之前讨论了什么？", "测试记忆Agent - 对话历史"),
    ]
    
    print("\n" + "=" * 70)
    print("  开始测试")
    print("=" * 70)
    
    for i, (task, desc) in enumerate(test_cases, 1):
        print(f"\n[测试 {i}/5] {desc}")
        result = system.process(task, context)
        print(f"\n>>> 最终回复:")
        print(result)
        print()
    
    # 高级功能：多Agent协作
    print("\n" + "=" * 70)
    print("  高级演示：多Agent协作")
    print("=" * 70)
    
    complex_task = "我正在做一个IoT项目，需要用到Redis缓存来存储传感器数据，同时要记住用户的偏好设置"
    print(f"\n复杂任务: {complex_task}\n")
    
    # 分步处理
    results = {}
    
    # 1. 理解上下文
    context_result = system.process("用户做什么工作？", context)
    results["context"] = context_result
    
    # 2. 搜索技术方案
    search_result = system.process("Redis在IoT中的应用", context)
    results["search"] = search_result
    
    # 3. 生成代码
    code_result = system.process("IoT传感器数据缓存代码示例", context)
    results["code"] = code_result
    
    # 整合
    print("\n>>> 多Agent协作结果:")
    print("-" * 60)
    print("【上下文理解】", results["context"].split("\n\n")[-1])
    print("【技术调研】", results["search"].split("\n\n")[-1][:100], "...")
    print("【代码方案】已生成Redis缓存代码")
    
    print("\n" + "=" * 70)
    print("演示完成！")
    print("=" * 70)


if __name__ == "__main__":
    demo()
