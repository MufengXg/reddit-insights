# SPEC - Reddit Insights Skill

## 项目目标

Reddit Insights 是一个 Reddit 数据收集与分析工具，用于从指定 subreddit 获取帖子和评论数据，使用 Kimi AI 进行智能内容分析，并生成美观的 Markdown 报告。

## 功能规格

### 核心功能

1. **数据获取**
   - 连接 Reddit API（通过 PRAW）
   - 获取指定 subreddit 的帖子（支持时间、点赞数过滤）
   - 获取帖子的高赞评论（支持点赞数过滤）
   - 下载帖子图片到本地

2. **智能分析（Kimi AI）**
   - 帖子内容综述（核心观点和讨论焦点）
   - 评论观点总结（主要观点和讨论趋势）
   - 整体趋势综述（社区话题分析和趋势洞察）

3. **报告生成**
   - 生成美观的 Markdown 报告
   - 包含统计数据、帖子详情、图片、评论精选
   - 保存原始数据（JSON，可选）

### 技术特性

- **OpenClaw Skill 兼容** - 可通过命令行参数调用
- **环境变量配置** - 使用 `.env` 文件管理 API 密钥
- **代理支持** - 支持 HTTP/HTTPS 代理访问 Reddit
- **类型注解** - 完整的 Python 类型提示

## 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                        main.py                               │
│                    Skill 入口/协调器                          │
└────────┬──────────────────────────────┬─────────────────────┘
         │                              │
    ┌────▼─────┐  ┌──────────────┐  ┌───▼──────────┐
    │ Reddit   │  │   Kimi AI    │  │   Report     │
    │ Fetcher  │  │   Analyzer   │  │   Generator  │
    └────┬─────┘  └──────┬───────┘  └──────┬───────┘
         │               │                 │
    ┌────▼───────────────▼─────────────────▼─────────────────┐
│              Reddit API (PRAW)                              │
│              Kimi API (Moonshot)                            │
└─────────────────────────────────────────────────────────────┘
```

## 模块说明

### RedditFetcher (`reddit_fetcher.py`)

**职责：** 封装 Reddit API 调用，获取帖子和评论数据

**主要方法：**
- `__init__(client_id, client_secret, user_agent)` - 初始化 PRAW 客户端
- `fetch_posts(subreddit, days_back, min_upvotes, max_posts)` - 获取帖子列表
- `fetch_comments(post_id, max_comments, min_upvotes)` - 获取高赞评论
- `fetch_posts_with_comments(...)` - 批量获取帖子及其评论

**评论过滤策略：**
- 按点赞数排序（从高到低）
- 可配置最小点赞数过滤
- 默认获取 20 条高赞评论

### Analyzer (`analyzer.py`)

**职责：** 使用 Kimi AI 进行智能内容分析

**主要方法：**
- `__init__(api_key, base_url, model, temperature, max_tokens)` - 初始化 Kimi 客户端
- `analyze_posts(posts, start_date, end_date)` - 批量分析帖子
- `_generate_post_insight(post)` - 生成单帖子内容综述
- `_generate_comment_summary(post)` - 生成评论观点总结
- `_generate_overview_insight(posts)` - 生成整体趋势综述

**Kimi 模型配置：**
- 模型：`kimi-k2.5`
- 温度：`1.0`（kimi-k2.5 只支持此值）
- 最大 tokens：`4096`

### ImageDownloader (`image_downloader.py`)

**职责：** 下载 Reddit 帖子图片

**主要方法：**
- `_get_image_url(post)` - 从帖子提取图片 URL
- `download_image(post, subreddit, date_str)` - 下载单张图片
- `download_images_batch(posts, subreddit, date_str)` - 批量下载
- `is_image_post(post)` - 检查是否是图片帖子

**支持的图片源：**
- 直接图片链接（.jpg/.png/.gif/.webp）
- Reddit 托管图片（i.redd.it）
- Imgur 图片
- Reddit 预览图

### ReportGenerator (`report_generator.py`)

**职责：** 生成 Markdown 格式的分析报告

**主要方法：**
- `generate_report(subreddit, posts_data, analysis, image_paths)` - 生成完整报告
- `_generate_post_section(post, image_paths, index)` - 生成单个帖子部分
- `save_report(subreddit, report_content, timestamp)` - 保存报告到文件

**报告结构：**
- 报告标题和时间范围
- 总体统计表格
- 本周话题综述（Kimi 生成）
- 热门帖子详情（每个帖子包含：标题、作者、点赞、内容、图片、综述、评论观点、热门评论）

### Config (`config.py`)

**职责：** 管理 Skill 配置

**配置类：**
- `RedditConfig` - Reddit API 配置
- `KimiConfig` - Kimi API 配置
- `FetchConfig` - 数据获取配置
- `ImageConfig` - 图片下载配置
- `OutputConfig` - 输出配置
- `SkillConfig` - 总配置

**配置来源：**
- 环境变量（`.env` 文件或系统环境变量）
- 默认值

## 数据流

```
1. main.py 解析命令行参数
2. 从 .env 加载配置（Reddit + Kimi API 密钥）
3. RedditFetcher 调用 Reddit API 获取帖子
4. 对每个帖子获取高赞评论
5. ImageDownloader 下载帖子图片
6. Analyzer 使用 Kimi API 生成内容综述
7. ReportGenerator 生成 Markdown 报告
8. 保存报告到 reports/ 目录
```

## 配置规格

### 环境变量配置（.env 文件）

```bash
# Reddit API 配置
REDDIT_CLIENT_ID=你的_client_id
REDDIT_CLIENT_SECRET=你的_client_secret
REDDIT_USER_AGENT=应用名/版本 by Reddit用户名

# Kimi API 配置
KIMI_API_KEY=sk-你的_api_key
KIMI_BASE_URL=https://api.moonshot.cn/v1

# 代理配置（可选）
HTTP_PROXY=http://127.0.0.1:7890
HTTPS_PROXY=http://127.0.0.1:7890
```

### 命令行参数

```bash
python main.py --subreddit AskReddit [选项]

选项：
  -s, --subreddit     目标 subreddit 名称（必需）
  -d, --days          获取最近 N 天的帖子（默认: 7）
  -p, --posts         最多获取帖子数（默认: 10）
  --min-upvotes       最小点赞数过滤（默认: 5）
  -o, --output        输出目录（默认: reports）
  --no-images         不下载图片
  --json              同时输出 JSON 原始数据
```

### Skill 配置（skill.yaml）

```yaml
name: reddit-insights
version: 1.0.0
dependencies:
  - praw>=7.7.1
  - python-dotenv>=1.0.0
  - requests>=2.32.0
  - openai>=1.0.0
```

## 技术栈

- **Python 3.12**
- **PRAW** - Reddit API 封装库
- **OpenAI SDK** - Kimi API 调用（兼容 OpenAI 接口）
- **python-dotenv** - 环境变量管理
- **requests** - HTTP 请求（图片下载）

## 文件输出

| 文件/目录 | 内容 | 格式 |
|-----------|------|------|
| `reports/reddit_insights_{subreddit}_{timestamp}.md` | Markdown 分析报告 | Markdown |
| `reports/raw_data_{subreddit}_{timestamp}.json` | 原始数据（可选） | JSON |
| `images/{subreddit}/{date}/` | 下载的图片 | 图片文件 |

## API 限制和注意事项

### Reddit API
- 速率限制：60 请求/分钟
- 需要正确的 user_agent（包含 Reddit 用户名）
- 某些网络可能需要代理才能访问

### Kimi API
- 模型 `kimi-k2.5` 只支持 `temperature=1.0`
- 需要有效的 API Key（从 https://platform.moonshot.cn/ 获取）
- 有 token 使用量限制（根据账户类型）

## 故障排查

### 401 Unauthorized（Reddit）
- 检查 Client ID 和 Client Secret 是否正确
- 确认 Reddit 应用类型是 "script"
- 检查 User Agent 格式是否正确

### SSL 连接错误
- 添加代理配置到 .env 文件
- 或使用 VPN

### Kimi API 400 错误
- 检查 `temperature` 是否为 `1.0`
- 检查 API Key 是否有效

## 扩展指南

### 添加新分析维度

1. 在 `analyzer.py` 中添加新的分析方法
2. 在 `analyze_posts()` 中调用新方法
3. 在 `report_generator.py` 中展示结果

### 集成其他 LLM

修改 `analyzer.py` 中的客户端初始化：
```python
self.client = OpenAI(
    api_key=api_key,
    base_url=其他服务商的base_url
)
```

### 自定义报告样式

修改 `report_generator.py` 中的 Markdown 模板。
