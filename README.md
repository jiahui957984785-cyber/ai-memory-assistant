# AI记忆助手系统

> 整合 Redis + ChromaDB + LLM 的智能AI助手

## 📁 项目结构

```
AI_Memory_Learning/
├── redis_memory_core.py      # Redis记忆核心类
├── vector_memory.py           # ChromaDB向量记忆
├── unified_ai_assistant.py    # 统一AI助手（整合版）
├── telegram_memory_bot.py     # Telegram Bot
├── langchain_multiagent.py    # 多智能体系统
├── iot_data_collector.py      # IoT数据采集
├── start_bot.py              # 一键启动脚本
├── requirements.txt           # 依赖列表
└── README.md                 # 说明文档
```

## 🚀 快速开始

### 1. 安装依赖

```bash
cd AI_Memory_Learning
pip install -r requirements.txt
```

### 2. 配置环境变量（可选）

```bash
# Telegram配置
export TG_API_ID=30740273
export TG_API_HASH=82b4bbb8bc5d83cf18e1fbb9dccdd887
export TG_SESSION=telegram_session

# OpenAI配置（可选）
export OPENAI_API_KEY=your-api-key
```

### 3. 运行

```bash
# 单独演示
python redis_memory_core.py      # Redis记忆
python unified_ai_assistant.py   # 统一助手
python iot_data_collector.py    # IoT系统

# 交互式启动
python start_bot.py
```

## 🧠 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                    AI记忆助手                            │
├─────────────────────────────────────────────────────────┤
│  用户输入                                                │
├─────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────────────┐    │
│  │  Level 1: 对话历史 (Redis List)                   │    │
│  │  Level 2: 结构化事实 (Redis Hash)                 │    │
│  │  Level 3: 向量记忆 (ChromaDB)                     │    │
│  └─────────────────────────────────────────────────┘    │
├─────────────────────────────────────────────────────────┤
│  LLM智能回复生成                                        │
└─────────────────────────────────────────────────────────┘
```

## 📦 核心模块

### 1. Redis记忆系统 (`redis_memory_core.py`)

```python
from redis_memory_core import RedisMemory

memory = RedisMemory(user_id="user1", use_fake=True)
memory.add_message("user", "你好，我叫张三")
memory.add_message("assistant", "你好张三！")
context = memory.get_formatted_context()
```

### 2. 向量记忆 (`vector_memory.py`)

```python
from vector_memory import VectorMemory

vm = VectorMemory(user_id="user1")
vm.add_memory("用户叫张三，是IoT工程师", {"type": "profile"})
results = vm.search("用户是什么职业？")
```

### 3. 统一助手 (`unified_ai_assistant.py`)

```python
from unified_ai_assistant import UnifiedAIMemory

ai = UnifiedAIMemory(user_id="user1")
reply = ai.generate_response("你好，我叫李四")
```

### 4. IoT数据采集 (`iot_data_collector.py`)

```python
from iot_data_collector import IoTDataCollector

iot = IoTDataCollector(device_id="ESP32_001")
data = iot.collect_all()
analysis = iot.analyze_environment(data)
```

## 🔧 Telegram Bot 部署

### 配置

编辑 `telegram_memory_bot.py` 中的配置：

```python
API_ID = 30740273
API_HASH = "82b4bbb8bc5d83cf18e1fbb9dccdd887"
SESSION_NAME = "telegram_session"  # 复用已有session
```

### 运行

```bash
python telegram_memory_bot.py
```

Bot会：
- 监听收到的消息
- 自动记忆对话上下文
- 提取用户关键信息
- 生成智能回复

## 📊 功能对比

| 功能 | redis_memory | vector_memory | unified_ai |
|------|--------------|---------------|------------|
| 短期记忆 | ✅ | ❌ | ✅ |
| 长期记忆 | ✅ | ✅ | ✅ |
| 语义搜索 | ❌ | ✅ | ✅ |
| LLM集成 | ❌ | ❌ | ✅ |
| 适合场景 | 对话历史 | 知识库 | 完整助手 |

## 🔮 进阶扩展

### 接入真实LLM

```python
import os
ai = UnifiedAIMemory(
    user_id="user1",
    openai_api_key=os.getenv("OPENAI_API_KEY")
)
```

### 部署到服务器

```bash
# 使用tmux保持后台运行
tmux new -s ai-bot
python telegram_memory_bot.py
# Ctrl+B, D 退出tmux
```

### 添加更多传感器

```python
# 在iot_data_collector.py中添加
def collect_custom_sensor(self, sensor_id, min_val, max_val):
    value = random.uniform(min_val, max_val)
    return SensorData(...)
```

## 📝 学习笔记

- `阶段一_学习笔记.md` - Redis记忆系统
- `阶段二_学习笔记.md` - Telegram Bot
- `阶段三_学习笔记.md` - LangChain多Agent
- `阶段4-8_进阶笔记.md` - LLM+向量+IoT整合

---

**Created: 2026-04-23**
