"""
AI助手系统 - Railway部署版本
支持硅基流动API
"""

import os
import sys
import io
import json
import requests
from flask import Flask, request, jsonify
from datetime import datetime

# Windows UTF-8
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

app = Flask(__name__)

# 从环境变量获取配置
SILICONFLOW_API_KEY = os.getenv("SILICONFLOW_API_KEY", "")
MODEL = os.getenv("MODEL", "Qwen/Qwen2.5-7B-Instruct")

# 对话历史
conversation_history = []


def chat_with_siliconflow(message, history=None):
    """调用硅基流动API"""
    if not SILICONFLOW_API_KEY:
        return "错误: 未配置SILICONFLOW_API_KEY环境变量"

    url = "https://api.siliconflow.cn/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {SILICONFLOW_API_KEY}",
        "Content-Type": "application/json"
    }

    # 构建消息列表
    messages = []
    if history:
        messages.extend(history)
    messages.append({"role": "user", "content": message})

    data = {
        "model": MODEL,
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 1000
    }

    try:
        response = requests.post(url, headers=headers, json=data, timeout=60)
        if response.status_code == 200:
            result = response.json()
            return result['choices'][0]['message']['content']
        else:
            return f"API错误: {response.status_code} - {response.text}"
    except Exception as e:
        return f"请求失败: {str(e)}"


@app.route('/')
def index():
    """首页"""
    return jsonify({
        "name": "AI Memory Assistant",
        "version": "1.0",
        "status": "running",
        "llm": "SiliconFlow (Qwen)",
        "api_configured": bool(SILICONFLOW_API_KEY),
        "model": MODEL,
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
    global conversation_history

    data = request.get_json()

    if not data or 'message' not in data:
        return jsonify({"error": "请提供 message 字段"}), 400

    message = data['message']

    # 获取AI回复
    reply = chat_with_siliconflow(message, conversation_history)

    # 保存对话历史（保留最近10轮）
    conversation_history.append({"role": "user", "content": message})
    conversation_history.append({"role": "assistant", "content": reply})
    if len(conversation_history) > 20:
        conversation_history = conversation_history[-20:]

    return jsonify({
        "reply": reply,
        "model": MODEL,
        "history_length": len(conversation_history),
        "timestamp": datetime.now().isoformat()
    })


@app.route('/reset', methods=['POST'])
def reset():
    """重置对话历史"""
    global conversation_history
    conversation_history = []
    return jsonify({"status": "reset", "message": "对话历史已清除"})


if __name__ == "__main__":
    port = int(os.getenv("PORT", 3000))
    print(f"启动AI助手服务，端口: {port}")
    print(f"模型: {MODEL}")
    print(f"API Key已配置: {'是' if SILICONFLOW_API_KEY else '否'}")
    app.run(host="0.0.0.0", port=port, debug=False)
