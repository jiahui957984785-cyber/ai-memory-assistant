"""
AI记忆助手 - 一键启动脚本
整合所有功能模块
"""

import sys
import io
import os

# Windows UTF-8支持
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from unified_ai_assistant import UnifiedAIMemory


def main():
    """主函数"""
    print("=" * 70)
    print("  AI记忆助手 - 启动中")
    print("=" * 70)
    
    # 从环境变量或配置文件获取配置
    api_id = int(os.getenv("TG_API_ID", "30740273"))
    api_hash = os.getenv("TG_API_HASH", "82b4bbb8bc5d83cf18e1fbb9dccdd887")
    session_name = os.getenv("TG_SESSION", "telegram_session")
    openai_key = os.getenv("OPENAI_API_KEY", None)
    
    # 创建统一AI记忆系统
    ai_memory = UnifiedAIMemory(
        user_id="telegram_user",
        use_redis=True,
        use_chroma=True,
        openai_api_key=openai_key
    )
    
    print("\n" + "=" * 70)
    print("  AI记忆助手已就绪！")
    print("=" * 70)
    print("""
可用命令:
  /start    - 开始对话
  /stats    - 查看记忆统计
  /history  - 查看对话历史
  /clear    - 清除记忆
  /quit     - 退出程序

或者直接输入消息与我对话！
""")
    
    # 简单命令行交互
    while True:
        try:
            user_input = input("\n你: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ["/quit", "/exit", "/q"]:
                print("再见！")
                break
            
            if user_input == "/stats":
                stats = ai_memory.get_stats()
                print("\n记忆统计:")
                for k, v in stats.items():
                    print(f"  {k}: {v}")
                continue
            
            if user_input == "/history":
                history = ai_memory.get_recent_history(limit=10)
                print("\n最近对话:")
                for msg in history:
                    role = "你" if msg["role"] == "user" else "AI"
                    print(f"  {role}: {msg['content'][:50]}...")
                continue
            
            if user_input == "/clear":
                ai_memory.redis.flushall()
                print("记忆已清除！")
                continue
            
            # 生成回复
            reply = ai_memory.generate_response(user_input)
            print(f"\nAI: {reply}")
            
        except KeyboardInterrupt:
            print("\n\n再见！")
            break
        except Exception as e:
            print(f"\n错误: {e}")
    
    ai_memory.close()


if __name__ == "__main__":
    main()
