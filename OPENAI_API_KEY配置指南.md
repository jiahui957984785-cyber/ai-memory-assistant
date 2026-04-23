# OpenAI API Key 配置指南

## 为什么需要 API Key

API Key 是使用 OpenAI GPT 模型的"通行证"。有了它，你的AI助手才能：
- 理解复杂问题
- 生成智能回复
- 记住对话上下文

## 获取 API Key（3分钟搞定）

### 步骤1: 访问 OpenAI 平台
打开浏览器访问: **https://platform.openai.com/api-keys**

### 步骤2: 登录/注册
- 如果有账号直接登录
- 如果没有，点击"Sign up"注册（支持邮箱或Google账号）

### 步骤3: 创建 API Key
1. 点击 **"Create new secret key"**
2. 给Key起个名字（如：MyAssistant）
3. 点击 **"Create"**
4. **立即复制保存**！Key只显示一次！

### 步骤4: 充值（可选）
- 新账号有 $5 免费额度
- 点击左侧 "Billing" → "Add to credit balance" 充值
- **建议先免费额度测试**

## 配置到项目

编辑 `config.py`，将 Key 填入：

```python
OPENAI_API_KEY = "sk-xxxxxxxxxxxxxxxxxxxxxxxx"  # 你的Key
MODEL = "gpt-3.5-turbo"  # 或 "gpt-4"（更贵但更强）
```

## 费用参考

| 模型 | 输入价格 | 输出价格 | 免费额度 |
|------|---------|---------|---------|
| gpt-3.5-turbo | $0.001/1K tokens | $0.002/1K tokens | $5 |
| gpt-4 | $0.03/1K tokens | $0.06/1K tokens | 无 |

**估算**: 一段普通对话约 500 tokens，成本不到 1 分钱。

## 测试 API Key

填入 Key 后运行：
```bash
python openai_integration.py
```

看到 "API连接成功！" 即表示配置正确 ✅

## 常见问题

**Q: API Key 安全吗？**
A: 建议不要分享 Key 给他人，可以在 .gitignore 中忽略 config.py

**Q: 额度用完了怎么办？**
A: 不会自动扣费，需要手动充值。建议设置用量警告。

**Q: 国内可以访问吗？**
A: OpenAI 对部分地区有限制。如果访问不了，可能需要代理。

---

你有 OpenAI API Key 吗？如果有的话直接发给我，我帮你配置好！
