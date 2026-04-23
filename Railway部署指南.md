# Railway 部署指南（免费 + 长期运行）

## 🚀 Railway 部署步骤

### 第一步：上传代码到GitHub

**1. 创建GitHub仓库**

1. 打开 https://github.com/new
2. 仓库名：`ai-memory-assistant`
3. 选择 **Private**（私有）
4. 点击 **Create repository**

**2. 初始化本地仓库并上传**

在项目目录执行：
```bash
cd C:\Users\CN802542\WorkBuddy\Claw\AI_Memory_Learning

git init
git add .
git commit -m "AI Memory Assistant v1.0"

git branch -M main
git remote add origin https://github.com/你的用户名/ai-memory-assistant.git
git push -u origin main
```

⚠️ **重要**：确保 `.env` 文件在 `.gitignore` 中（不要上传API Key）

---

### 第二步：部署到Railway

**1. 注册Railway**

1. 打开 https://railway.app
2. 点击 **Login** → 用 **GitHub** 登录
3. 授权访问

**2. 创建新项目**

1. 点击 **New Project**
2. 选择 **Deploy from GitHub repo**
3. 选择你刚创建的仓库 `ai-memory-assistant`

**3. 配置环境变量**

1. 点击项目 → **Settings**
2. 找到 **Environment Variables**
3. 添加：

```
OPENAI_API_KEY = 你的API Key
MODEL = gpt-3.5-turbo
```

**4. 部署**

Railway会自动：
- 检测到 `requirements.txt` → 安装依赖
- 检测到 `main.py` → 启动服务
- 分配一个公网URL

---

### 第三步：验证部署

部署完成后，Railway会给你一个URL，例如：
```
https://ai-memory-assistant.up.railway.app
```

测试API：
```bash
# 健康检查
curl https://你的URL/health

# 发送消息
curl -X POST https://你的URL/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "你好！"}'
```

---

## 📊 Railway 免费额度

| 项目 | 免费额度 |
|------|---------|
| 运行时间 | 500小时/月 |
| 磁盘空间 | 1GB |
| 网络流量 | 100GB/月 |
| 数据库 | 可用 |

**够用吗？**
- 500小时 = 24小时 × 20天 ≈ 每天跑20小时
- 如果不够，可以第二天凌晨自动重置

---

## 🔧 Railway 常用命令

```bash
# 查看日志
railway logs

# 重启服务
railway up

# 设置环境变量
railway variables set OPENAI_API_KEY=xxx
```

---

## ⚠️ 注意事项

1. **Railway睡眠政策**：如果5分钟内没有请求，服务会休眠（下次请求会自动唤醒）
2. **唤醒延迟**：从睡眠唤醒需要10-20秒
3. **免费额度用完**：服务会暂停，需要等到下个月或升级付费版

---

## 🎯 下一步操作清单

- [ ] 创建GitHub账号（如果没有）
- [ ] 创建仓库并上传代码
- [ ] 注册Railway并连接GitHub
- [ ] 部署项目
- [ ] 充值OpenAI API（如果还没充）
- [ ] 测试API

---

## 💡 提示

Railway部署成功后，你的AI助手就可以：
- 24小时在线
- 通过HTTP API访问
- 接收来自任何地方的请求

**快去操作吧！有问题随时问我！**
