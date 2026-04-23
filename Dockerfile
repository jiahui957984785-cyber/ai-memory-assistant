FROM python:3.11-slim

LABEL maintainer="AI Assistant"
LABEL description="AI Memory Assistant with Redis and ChromaDB"

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 创建数据目录
RUN mkdir -p /app/chroma_db /app/logs

# 环境变量
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

# 端口
EXPOSE 3000

# 启动命令
CMD ["python", "start_bot.py"]
