#!/usr/bin/env python3
"""
详细诊断 Reddit 401 错误
"""

import os
import sys

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

import praw
from prawcore.exceptions import ResponseException

print("=" * 70)
print("Reddit 401 错误详细诊断")
print("=" * 70)
print()

# 获取凭据
client_id = os.getenv("REDDIT_CLIENT_ID", "")
client_secret = os.getenv("REDDIT_CLIENT_SECRET", "")
user_agent = os.getenv("REDDIT_USER_AGENT", "reddit-insights-test/1.0")

print(f"Client ID: {client_id}")
print(f"Client Secret: {client_secret[:10]}...")
print(f"User Agent: {user_agent}")
print()

try:
    reddit = praw.Reddit(
        client_id=client_id,
        client_secret=client_secret,
        user_agent=user_agent
    )

    print(f"✓ PRAW 初始化成功")
    print(f"  read_only: {reddit.read_only}")
    print()

    # 尝试访问 API
    print("尝试获取 r/test 的信息...")
    subreddit = reddit.subreddit("test")

    # 这里会触发 API 调用
    title = subreddit.title
    print(f"✓ 成功! r/test 标题: {title}")

except ResponseException as e:
    print(f"❌ Reddit API 错误 (HTTP {e.response.status_code})")
    print()

    try:
        error_data = e.response.json()
        print("错误详情:")
        print(f"  {error_data}")
    except:
        print(f"  原始响应: {e.response.text}")

    print()
    print("=" * 70)
    print("401 错误排查指南")
    print("=" * 70)
    print("""
401 未授权错误意味着你的凭据不正确。请按以下步骤检查：

1. 检查 Client ID 是否正确
   - 访问: https://www.reddit.com/prefs/apps
   - Client ID 是应用名称"下方"的那串字符
   - 注意：不是应用名称，不是 Secret

2. 检查 Client Secret 是否正确
   - 点击应用下方的 "edit"
   - Secret 显示在 "secret" 标签后面
   - 重新复制一遍，确保没有遗漏字符

3. 检查 Reddit 应用类型
   - 必须是 "script" 类型
   - 其他类型（web app, installed app）不能用于脚本

4. 检查 User Agent 格式
   - 必须包含 "by 你的Reddit用户名"
   - 例如: "reddit-insights/1.0 by Murphy"

5. 检查 Reddit 账号状态
   - 新账号可能需要邮箱验证
   - 检查是否被 Reddit 限制

快速验证方法：
1. 访问 https://www.reddit.com/prefs/apps
2. 找到你的应用
3. 点击 "edit"
4. 对比 .env 文件中的值是否完全一致
""")

except Exception as e:
    print(f"❌ 其他错误: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
