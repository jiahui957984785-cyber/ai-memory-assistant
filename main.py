"""
AI助手系统 - Railway部署版本
支持HTTP API调用
"""

import os
import sys
import io
import json
from flask import Flask, request, jsonify
from datetime import datetime

# Windows UTF-8
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# 导入组件
from unified_ai_assistant import UnifiedAIMemory

app = Flask(__name__)

# 从环境变量获取配置
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
MODEL = os.getenv("MODEL", "gpt-3.5-turbo")

# 创建AI助手实例
ai = UnifiedAIMemory(
    user_id="railway_user",
    use_redis=True,
    use_chroma=True,
    openai_api_key=OPENAI_API_KEY if OPENAI_API_KEY else None,
    model=MODEL
)


@app.route('/')
def index():
    """首页"""
    return jsonify({
        "name": "AI Memory Assistant",
        "version": "1.0",
        "status": "running",
        "llm_connected": ai.use_llm,
        "timestamp": datetime.now().isoformat()
    })


@app.route('/health')
def health():
    """健康检查"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    })


@app.route('/chat', methods=['POST'])
def chat():
    """聊天接口"""
    data = request.get_json()
    
    if not data or 'message' not in data:
        return jsonify({"error": "请提供 message 字段"}), 400
    
    message = data['message']
    
    try:
        reply = ai.generate_response(message)
        
        return jsonify({
            "reply": reply,
            "user_id": "railway_user",
            "llm_used": ai.use_llm,
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/stats')
def stats():
    """获取统计信息"""
    return jsonify(ai.get_stats())


@app.route('/facts')
def facts():
    """获取已知事实"""
    return jsonify(ai.get_all_facts())


@app.route('/clear', methods=['POST'])
def clear():
    """清除对话历史"""
    if ai.redis:
        ai.redis.delete(ai.history_key)
    return jsonify({"status": "cleared"})


if __name__ == "__main__":
    port = int(os.getenv("PORT", 3000))
    print(f"启动AI助手服务，端口: {port}")
    app.run(host="0.0.0.0", port=port, debug=False)
