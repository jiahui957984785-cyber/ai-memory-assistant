# AI记忆缓存系统 - Redis实现

## 核心原理

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   用户消息   │ ──► │  记忆缓存层   │ ──► │   AI响应    │
└─────────────┘     └──────────────┘     └─────────────┘
                          │
                          ▼
                   ┌──────────────┐
                   │    Redis     │
                   │  - 对话历史   │
                   │  - 关键信息   │
                   │  - 用户画像   │
                   └──────────────┘
```

## 关键概念

### 1. 短期记忆 (对话上下文)
- 最近 N 条对话
- 直接存入 Redis List
- 自动过期清理

### 2. 长期记忆 (持久化知识)
- 用户偏好、项目信息
- 存入 Redis Hash
- 定期更新

### 3. 记忆压缩
- 当对话过长时
- LLM 提取关键信息
- 压缩后再存入上下文

## Redis 数据结构使用

| 数据类型 | 用途 | 示例 Key |
|---------|------|---------|
| String | 单值存储 | `user:{id}:profile` |
| Hash | 用户画像 | `user:{id}:info` |
| List | 对话历史 | `chat:{session}:history` |
| Sorted Set | 重要度排序 | `user:{id}:important` |
| Set | 话题标签 | `user:{id}:interests` |

## 使用方式

```python
from redis_memory import RedisMemory

# 初始化（本地fakeredis演示）
memory = RedisMemory(user_id="test_user", use_fake=True)

# 添加对话
memory.add_message("user", "我叫张三，从事IoT开发")
memory.add_message("assistant", "好的张三，我记住你了！")

# 获取上下文
context = memory.get_context()
print(context)

# 提取并保存关键信息
memory.extract_and_save_facts()

# 关闭
memory.close()
```

## 进阶：真实Redis连接

```python
# 安装真实Redis后修改配置
memory = RedisMemory(
    user_id="test_user",
    host="localhost",
    port=6379,
    use_fake=False  # 使用真实Redis
)
```
"""

print(__doc__)
