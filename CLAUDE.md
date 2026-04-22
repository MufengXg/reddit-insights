# CLAUDE.md - Reddit Insights Skill

项目上下文文档，供 Claude Code 使用。

## 项目简介

Reddit Insights 是一个 Reddit 数据收集与分析工具，从指定 subreddit 获取帖子和评论，使用 Kimi AI 进行智能内容分析，并生成美观的 Markdown 报告。

**使用场景：**
- 定期追踪 subreddit 热门话题
- 快速了解社区讨论趋势
- 为内容创作收集素材和观点

## 技术栈

- **语言：** Python 3.12
- **主要依赖：**
  - `praw` - Reddit API 封装
  - `openai` - Kimi API 调用（兼容 OpenAI SDK）
  - `python-dotenv` - 环境变量管理
  - `requests` - HTTP 请求（图片下载）

## 文件结构

```
reddit-insights/
├── main.py                  # Skill 入口，命令行参数解析
├── reddit_fetcher.py        # RedditFetcher - API 数据获取
├── analyzer.py              # Analyzer - Kimi AI 分析
├── image_downloader.py      # ImageDownloader - 图片下载
├── report_generator.py      # ReportGenerator - Markdown 报告
├── config.py                # 配置管理模块
├── skill.yaml               # OpenClaw Skill 配置
├── requirements.txt         # Python 依赖
├── .env.example             # 环境变量模板
├── SETUP.md                 # Reddit API 设置指南
├── README.md                # 项目说明
├── SPEC.md                  # 项目规格文档
├── CLAUDE.md               # 本文件
├── test_skill.py           # 测试套件
├── test_setup.py           # 配置测试
├── test_offline.py         # 离线测试（模拟数据）
├── diagnose_reddit.py      # Reddit 连接诊断
├── debug_401.py            # 401 错误诊断
├── verify_credentials.py   # 凭据格式验证
└── reports/                # 生成的报告目录
```

## 常用命令

### 安装依赖
```bash
pip install -r requirements.txt
```

### 配置环境变量
```bash
cp .env.example .env
# 编辑 .env 填入你的 API 密钥
```

### 运行主程序
```bash
# 基础用法
python main.py --subreddit AskReddit

# 完整参数
python main.py -s technology -d 3 -p 5 --min-upvotes 10
```

### 测试和诊断
```bash
# 测试配置和 API 连接
python test_setup.py

# 运行完整测试套件
python test_skill.py

# 离线测试（无需 Reddit 连接）
python test_offline.py

# 诊断 Reddit 连接问题
python diagnose_reddit.py

# 验证凭据格式
python verify_credentials.py

# 详细 401 错误诊断
python debug_401.py
```

## 配置说明

### 环境变量（.env 文件）

```bash
# Reddit API（从 https://www.reddit.com/prefs/apps 获取）
REDDIT_CLIENT_ID=你的_client_id
REDDIT_CLIENT_SECRET=你的_client_secret
REDDIT_USER_AGENT=python:topic_insight:v1.0.0 (by /u/你的用户名)

# Kimi API（从 https://platform.moonshot.cn/ 获取）
KIMI_API_KEY=sk-你的_api_key
KIMI_BASE_URL=https://api.moonshot.cn/v1

# 代理配置（如果需要）
HTTP_PROXY=http://127.0.0.1:7890
HTTPS_PROXY=http://127.0.0.1:7890
```

### 配置要点

1. **Reddit User Agent** 必须包含你的 Reddit 用户名
2. **Kimi temperature** 必须为 `1.0`（kimi-k2.5 限制）
3. **代理配置** 根据你的代理软件修改端口

## 核心类说明

### RedditFetcher

```python
from reddit_fetcher import RedditFetcher

fetcher = RedditFetcher(
    client_id="your_id",
    client_secret="your_secret",
    user_agent="your_user_agent"
)

posts = fetcher.fetch_posts_with_comments(
    subreddit_name="AskReddit",
    days_back=7,
    min_upvotes=5,
    max_posts=10,
    max_comments_per_post=20,
    min_comment_upvotes=3  # 只获取点赞 >= 3 的评论
)
```

### Analyzer (Kimi AI)

```python
from analyzer import Analyzer

analyzer = Analyzer(
    api_key="sk-your_key",
    base_url="https://api.moonshot.cn/v1",
    model="kimi-k2.5",
    temperature=1.0,  # 必须为此值
    max_tokens=4096
)

analysis = analyzer.analyze_posts(
    posts=posts,
    start_date="2024-04-15",
    end_date="2024-04-22"
)
```

### ImageDownloader

```python
from image_downloader import ImageDownloader

downloader = ImageDownloader(
    save_dir="images",
    max_size_mb=10
)

# 支持 PRAW 对象和字典
image_paths = downloader.download_images_batch(
    posts=posts,  # 可以是 PRAW 对象列表或字典列表
    subreddit="AskReddit",
    date_str="2024-04-22"
)
```

### ReportGenerator

```python
from report_generator import ReportGenerator

report_gen = ReportGenerator(save_dir="reports")

report_content = report_gen.generate_report(
    subreddit="AskReddit",
    posts_data=posts,
    analysis=analysis,
    image_paths=image_paths
)

report_path = report_gen.save_report(
    subreddit="AskReddit",
    report_content=report_content
)
```

## 数据格式

### 帖子数据 (Post)

```python
{
    'id': str,                    # 帖子 ID
    'title': str,                 # 标题
    'author': str,                # 作者用户名
    'score': int,                 # 点赞数
    'upvote_ratio': float,        # 点赞比例
    'num_comments': int,          # 评论数
    'created_utc': float,         # UTC 时间戳
    'created_datetime': str,      # 格式化时间
    'url': str,                   # 外部链接
    'permalink': str,             # Reddit 永久链接
    'selftext': str,              # 帖子正文
    'is_self': bool,              # 是否是文本帖
    'link_flair_text': str,       # 标签
    'has_image': bool,            # 是否有图片
    'comments': [...],            # 评论列表
    'insight': str,               # Kimi 生成的内容综述
    'comment_summary': str        # Kimi 生成的评论观点总结
}
```

### 评论数据 (Comment)

```python
{
    'id': str,                    # 评论 ID
    'author': str,                # 作者用户名
    'body': str,                  # 评论内容
    'score': int,                 # 点赞数
    'created_utc': float,         # UTC 时间戳
    'created_datetime': str,      # 格式化时间
    'is_submitter': bool,         # 是否是楼主
    'parent_id': str              # 父评论 ID
}
```

## 开发注意事项

### 兼容性处理

`image_downloader.py` 同时支持 PRAW 对象和字典：
```python
# 内部辅助方法处理类型差异
_get_post_id(post)      # 兼容获取 ID
_get_post_title(post)   # 兼容获取标题
_get_image_url(post)    # 兼容获取图片 URL
```

### API 限制

**Reddit API：**
- 速率限制：60 请求/分钟
- PRAW 内置自动重试和等待
- 某些网络需要代理

**Kimi API：**
- `kimi-k2.5` 只支持 `temperature=1.0`
- 注意 token 使用量

### 错误处理

主要错误类型：
- `401 Unauthorized` - Reddit 凭据错误
- `SSLError` - 网络连接问题（需要代理）
- `ResponseException` - Reddit API 错误

### 代码规范

- 使用类型注解（`from typing import ...`）
- 类和方法添加 docstring
- 中文注释和输出
- 使用 f-string 格式化

## 快速参考

| 任务 | 文件/命令 |
|------|----------|
| 修改 Reddit 配置 | 编辑 `.env` |
| 修改分析逻辑 | 编辑 `analyzer.py` |
| 修改报告样式 | 编辑 `report_generator.py` |
| 添加新配置项 | 编辑 `config.py` |
| 查看生成的报告 | 打开 `reports/*.md` |
| 运行程序 | `python main.py --subreddit AskReddit` |
| 测试配置 | `python test_setup.py` |
| 诊断问题 | `python diagnose_reddit.py` |

## 故障排查速查表

| 问题 | 可能原因 | 解决方案 |
|------|----------|----------|
| 401 Unauthorized | Reddit 凭据错误 | 检查 Client ID/Secret，确认应用类型是 script |
| SSL 连接错误 | 网络被拦截 | 添加代理配置到 .env |
| Kimi 400 错误 | temperature 不为 1.0 | 检查 config.py 中的默认值 |
| 'dict' has no 'title' | 类型不兼容 | 已修复，确保使用最新代码 |
| 评论获取为 0 | 评论点赞数过低 | 调整 `min_comment_upvotes` 参数 |

## 扩展方向

1. **支持其他 LLM** - 修改 `analyzer.py` 中的客户端初始化
2. **添加情感分析** - 在分析模块中添加 sentiment 字段
3. **数据持久化** - 使用数据库替代 JSON 文件
4. **Web 界面** - 添加 Flask/FastAPI 前端
5. **定时任务** - 使用 cron/systemd 定期运行
