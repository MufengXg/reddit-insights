# Reddit API 设置指南

## 第一步：创建 Reddit 应用

1. **登录 Reddit**
   - 访问 https://www.reddit.com
   - 使用你的 Reddit 账号登录

2. **创建应用**
   - 访问 https://www.reddit.com/prefs/apps
   - 滚动到页面底部，点击 "create another app..." 或 "are you a developer? create an app..."
   
3. **填写应用信息**
   - **name**: 给你的应用起个名字，例如 "Reddit Insights"
   - **App type**: 选择 "script"
   - **description**: 可选，填写应用描述
   - **about url**: 可选
   - **redirect uri**: 填写 `http://localhost:8080` (script 类型需要这个，但我们不会用到)
   - 点击 "create app"

4. **获取凭据**
   创建成功后，你会看到：
   - 应用名称下面的一串字符（14个字符）= **client_id**
   - "secret" 后面的一串字符 = **client_secret**
   
   **重要**: 不要分享你的 client_secret！

## 第二步：配置项目

1. **复制配置文件**
   ```bash
   cp config.example.json config.json
   ```

2. **编辑 config.json**
   打开 `config.json` 文件，填入你的信息：
   ```json
   {
     "reddit": {
       "client_id": "你的client_id（14个字符）",
       "client_secret": "你的client_secret",
       "user_agent": "reddit-insights/0.1 by 你的Reddit用户名"
     },
     "filters": {
       "subreddit": "physicaltherapy",
       "days_back": 7,
       "min_upvotes": 10,
       "max_posts": 50
     }
   }
   ```

   **注意**: 
   - `user_agent` 中的 "你的Reddit用户名" 要替换成你的实际用户名
   - 保持 `user_agent` 的格式为: `应用名/版本号 by Reddit用户名`

## 第三步：测试连接

运行测试脚本：
```bash
python test_praw.py
```

如果一切正常，你应该能看到：
- ✓ 已连接到 Reddit
- ✓ 成功访问 r/physicaltherapy
- ✓ 获取到帖子和评论

## 常见问题

### 1. "401 Unauthorized" 错误
- 检查 client_id 和 client_secret 是否正确
- 确保没有多余的空格或引号

### 2. "429 Too Many Requests" 错误
- Reddit API 有速率限制
- 等待几分钟后再试

### 3. "403 Forbidden" 错误
- 检查 user_agent 格式是否正确
- 确保包含了你的 Reddit 用户名

### 4. "Redirect URI 不匹配" 错误
- 在 Reddit 应用设置中确保 redirect uri 设置为 `http://localhost:8080`

## 下一步

设置完成后，你可以：

1. **运行主程序**
   ```bash
   python main.py
   ```
   这会获取数据并生成分析报告

2. **自定义过滤条件**
   编辑 `config.json` 中的 `filters` 部分：
   - `subreddit`: 想要分析的论坛名称
   - `days_back`: 获取几天前的帖子
   - `min_upvotes`: 最小点赞数
   - `max_posts`: 最多获取多少个帖子

3. **集成语言模型**
   后续可以在 `analyzer.py` 中集成 OpenAI API 或其他语言模型来做更深入的分析
