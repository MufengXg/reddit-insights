# Reddit Insights

Reddit 热门内容洞察工具。获取指定 subreddit 的帖子，使用 Kimi AI 进行智能分析，生成美观的 Markdown 报告。

## 功能特点

- 📊 **数据获取** - 从 Reddit 获取帖子和高赞评论
- 🤖 **AI 分析** - 使用 Kimi K2.5 生成内容综述和趋势洞察
- 🖼️ **图片下载** - 自动下载帖子图片到本地
- 📝 **报告生成** - 生成美观的 Markdown 格式报告
- 🔧 **OpenClaw 兼容** - 可作为 OpenClaw Skill 使用

## 安装

### 1. 克隆项目

```bash
git clone https://github.com/yourusername/reddit-insights.git
cd reddit-insights
```

### 2. 创建虚拟环境

```bash
python3 -m venv .venv
source .venv/bin/activate  # Linux/Mac
# 或 .venv\Scripts\activate  # Windows
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 填入你的 API 密钥
```

## 配置

编辑 `.env` 文件：

```bash
# Reddit API（从 https://www.reddit.com/prefs/apps 获取）
REDDIT_CLIENT_ID=你的_client_id
REDDIT_CLIENT_SECRET=你的_client_secret
REDDIT_USER_AGENT=python:topic_insight:v1.0.0 (by /u/你的用户名)

# Kimi API（从 https://platform.moonshot.cn/ 获取）
KIMI_API_KEY=sk-你的_api_key

# 代理配置（如果需要）
HTTP_PROXY=http://127.0.0.1:7890
HTTPS_PROXY=http://127.0.0.1:7890
```

## 使用方法

### 命令行

```bash
# 基础用法
python main.py --subreddit AskReddit

# 完整参数
python main.py -s technology -d 3 -p 5 --min-upvotes 10

# 参数说明
# -s, --subreddit    目标 subreddit（必需）
# -d, --days         获取最近 N 天的帖子（默认: 7）
# -p, --posts        最多获取帖子数（默认: 10）
# --min-upvotes      最小点赞数过滤（默认: 5）
# --no-images        不下载图片
# --json             同时输出 JSON 数据
```

### 输出

- **Markdown 报告** - `reports/reddit_insights_{subreddit}_{timestamp}.md`
- **下载的图片** - `images/{subreddit}/{date}/`

## 项目结构

```
reddit-insights/
├── main.py                 # 主程序入口
├── reddit_fetcher.py       # Reddit API 数据获取
├── analyzer.py             # Kimi AI 分析
├── image_downloader.py     # 图片下载
├── report_generator.py     # Markdown 报告生成
├── config.py               # 配置管理
├── skill.yaml              # OpenClaw Skill 配置
├── requirements.txt        # Python 依赖
├── .env.example            # 环境变量模板
├── README.md               # 本文件
├── SETUP.md                # Reddit API 设置指南
├── SPEC.md                 # 项目规格文档
├── CLAUDE.md               # 开发文档
└── tests/                  # 测试和诊断工具
    ├── test_setup.py
    ├── test_offline.py
    ├── diagnose_reddit.py
    └── ...
```

## 故障排查

### 401 Unauthorized

- 检查 Reddit Client ID 和 Client Secret 是否正确
- 确认 Reddit 应用类型是 "script"
- 检查 User Agent 格式（必须包含 Reddit 用户名）

### SSL 连接错误

- 你的网络可能需要代理才能访问 Reddit
- 在 `.env` 文件中添加代理配置

### Kimi API 400 错误

- `kimi-k2.5` 模型只支持 `temperature=1.0`
- 检查 API Key 是否有效

## 测试

```bash
# 测试配置和 API 连接
python tests/test_setup.py

# 离线测试（使用模拟数据）
python tests/test_offline.py

# 诊断 Reddit 连接
python tests/diagnose_reddit.py
```

## 技术栈

- Python 3.12
- PRAW - Reddit API 封装
- OpenAI SDK - Kimi API 调用
- python-dotenv - 环境变量管理

## 许可证

MIT License
