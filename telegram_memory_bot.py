"""
Telegram Bot + AI记忆系统
自动回复 + 上下文记忆
"""

import asyncio
import json
import sys
import io

# Windows UTF-8支持
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from telethon import TelegramClient
from telethon.tl.types import UpdateNewMessage, Message
from telethon.events import NewMessage
import openai

# 导入记忆系统
from redis_memory_core import RedisMemory


class TelegramMemoryBot:
    """带记忆的Telegram Bot"""
    
    def __init__(
        self,
        api_id: int,
        api_hash: str,
        bot_token: str,  # 可以用个人账号或Bot
        session_name: str = "telegram_memory_bot",
        openai_api_key: str = None
    ):
        self.api_id = api_id
        self.api_hash = api_hash
        self.bot_token = bot_token
        self.session_name = session_name
        self.openai_api_key = openai_api_key
        
        # 创建Telegram客户端
        # 如果是Bot Token，用Bot方法
        if ":" in bot_token and len(bot_token.split(":")[0]) > 5:
            # 这是Bot Token
            self.use_bot = True
            print("[Bot] 使用 Bot Token 模式")
        else:
            # 这是个人账号session
            self.use_bot = False
            print("[Bot] 使用个人账号模式")
        
        # 创建客户端
        self.client = TelegramClient(session_name, api_id, api_hash)
        
        # 记忆系统字典（按对话ID存储）
        self.memories = {}
        
        # OpenAI客户端
        if openai_api_key:
            self.openai_client = openai.OpenAI(api_key=openai_api_key)
        else:
            self.openai_client = None
    
    def get_memory(self, chat_id: str) -> RedisMemory:
        """获取或创建对话记忆"""
        if chat_id not in self.memories:
            self.memories[chat_id] = RedisMemory(
                user_id=f"telegram_{chat_id}",
                use_fake=True,
                max_history=20,
                ttl_hours=24
            )
            print(f"[记忆] 为对话 {chat_id} 创建新记忆")
        return self.memories[chat_id]
    
    async def generate_response(self, chat_id: str, user_message: str) -> str:
        """生成AI回复（带记忆）"""
        memory = self.get_memory(chat_id)
        
        # 如果有OpenAI API，使用真实LLM
        if self.openai_client:
            # 构建带记忆的prompt
            context = memory.get_formatted_context(limit=5)
            facts = memory.get_facts()
            
            system_prompt = """你是一个智能助手，擅长对话和回答问题。
你已经记住了用户的背景信息，请结合这些信息给出更个性化的回复。"""
            
            if facts.get("user_name"):
                system_prompt += f"\n用户名叫 {facts['user_name']}。"
            if facts.get("occupation"):
                system_prompt += f"\n用户从事 {facts['occupation']} 工作。"
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": context + f"\n\n用户: {user_message}"}
                ],
                max_tokens=500,
                temperature=0.8
            )
            reply = response.choices[0].message.content
        else:
            # 无API时的简单回复演示
            facts = memory.get_facts()
            
            if "叫" in user_message and "名字" in user_message:
                if facts.get("user_name"):
                    reply = f"你叫{facts['user_name']}，我记着呢！"
                else:
                    reply = "我还不知道你叫什么名字呢，你叫什么？"
            elif facts.get("user_name") and "记" in user_message:
                reply = f"我记得你叫{facts['user_name']}，从事{facts.get('occupation', '未知')}工作，对吧？"
            elif any(word in user_message for word in ["你好", "hi", "hello"]):
                name = facts.get("user_name", "朋友")
                reply = f"你好 {name}！有什么我可以帮你的吗？"
            else:
                reply = f"收到你的消息：{user_message[:30]}... 我记住了！"
        
        return reply
    
    async def handle_message(self, event: NewMessage):
        """处理收到的消息"""
        message = event.message
        
        # 忽略空消息
        if not message.text or not message.text.strip():
            return
        
        # 获取聊天ID
        chat_id = str(message.chat_id)
        sender = await message.get_sender()
        sender_name = getattr(sender, 'first_name', 'Unknown')
        
        print(f"\n[收到消息] {sender_name}: {message.text[:50]}")
        
        # 添加用户消息到记忆
        memory = self.get_memory(chat_id)
        memory.add_message("user", f"{sender_name}: {message.text}")
        
        # 生成回复
        reply = await self.generate_response(chat_id, message.text)
        
        # 添加AI回复到记忆
        memory.add_message("assistant", reply)
        
        # 提取关键信息
        if len(memory.get_context()) >= 2:
            memory.extract_and_save_facts()
        
        # 发送回复
        await event.reply(reply)
        print(f"[发送回复] {reply[:50]}")
    
    async def start(self):
        """启动Bot"""
        print("=" * 60)
        print("Telegram Bot + AI记忆系统 启动中...")
        print("=" * 60)
        
        # 启动客户端
        await self.client.start()
        
        # 添加事件处理器
        self.client.add_event_handler(
            self.handle_message,
            NewMessage(incoming=True)
        )
        
        print("[Bot] 正在监听消息... 按 Ctrl+C 停止")
        
        # 保持运行
        await self.client.run_until_disconnected()
    
    async def stop(self):
        """停止Bot"""
        # 保存所有记忆
        for chat_id, memory in self.memories.items():
            print(f"[保存记忆] {chat_id}")
            memory.close()
        
        await self.client.disconnect()
        print("[Bot] 已停止")


async def main():
    """主函数"""
    # 配置
    API_ID = 30740273
    API_HASH = "82b4bbb8bc5d83cf18e1fbb9dccdd887"
    
    # 选择模式：
    # 1. 用个人账号session文件
    # 2. 用Bot Token
    USE_SESSION = True
    BOT_TOKEN = ""  # 填入Bot Token
    
    if USE_SESSION:
        # 使用已有的session文件（之前创建的telegram_session）
        bot = TelegramMemoryBot(
            api_id=API_ID,
            api_hash=API_HASH,
            bot_token="session",  # 随便填，只是标识
            session_name="telegram_session",  # 复用之前的session
            openai_api_key=None  # 不使用真实LLM
        )
    else:
        # 使用Bot Token（需要先和Bot私聊让它记住你）
        if not BOT_TOKEN:
            print("请设置BOT_TOKEN")
            return
        bot = TelegramMemoryBot(
            api_id=API_ID,
            api_hash=API_HASH,
            bot_token=BOT_TOKEN,
            session_name="bot_session",
            openai_api_key=None
        )
    
    try:
        await bot.start()
    except KeyboardInterrupt:
        print("\n[Bot] 正在关闭...")
        await bot.stop()


if __name__ == "__main__":
    asyncio.run(main())
