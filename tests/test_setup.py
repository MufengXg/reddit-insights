#!/usr/bin/env python3
"""
配置测试脚本 - 验证环境变量和 API 连接
"""

import os
import sys

# 尝试加载 .env 文件
try:
    from dotenv import load_dotenv
    if load_dotenv():
        print("✓ 已加载 .env 文件")
    else:
        print("⚠ 未找到 .env 文件，使用系统环境变量")
except ImportError:
    print("⚠ python-dotenv 未安装，使用系统环境变量")

print()

# 检查 Reddit 配置
print("=" * 60)
print("Reddit API 配置检查")
print("=" * 60)

reddit_client_id = os.getenv("REDDIT_CLIENT_ID")
reddit_client_secret = os.getenv("REDDIT_CLIENT_SECRET")
reddit_user_agent = os.getenv("REDDIT_USER_AGENT")

if reddit_client_id:
    print(f"✓ REDDIT_CLIENT_ID: {reddit_client_id[:8]}...")
else:
    print("❌ REDDIT_CLIENT_ID: 未设置")

if reddit_client_secret:
    print(f"✓ REDDIT_CLIENT_SECRET: {reddit_client_secret[:8]}...")
else:
    print("❌ REDDIT_CLIENT_SECRET: 未设置")

if reddit_user_agent:
    print(f"✓ REDDIT_USER_AGENT: {reddit_user_agent}")
else:
    print("⚠ REDDIT_USER_AGENT: 未设置，将使用默认值")

print()

# 检查 Kimi 配置
print("=" * 60)
print("Kimi API 配置检查")
print("=" * 60)

kimi_api_key = os.getenv("KIMI_API_KEY")
kimi_base_url = os.getenv("KIMI_BASE_URL", "https://api.moonshot.cn/v1")

if kimi_api_key:
    print(f"✓ KIMI_API_KEY: {kimi_api_key[:12]}...")
    print(f"✓ KIMI_BASE_URL: {kimi_base_url}")
else:
    print("❌ KIMI_API_KEY: 未设置")

print()

# 测试连接
def test_reddit_connection():
    """测试 Reddit API 连接"""
    print("=" * 60)
    print("测试 Reddit API 连接")
    print("=" * 60)

    if not reddit_client_id or not reddit_client_secret:
        print("❌ 缺少 Reddit API 凭据，跳过测试")
        return False

    try:
        import praw
        reddit = praw.Reddit(
            client_id=reddit_client_id,
            client_secret=reddit_client_secret,
            user_agent=reddit_user_agent or "reddit-insights-test/1.0"
        )

        # 获取一个帖子测试连接
        subreddit = reddit.subreddit("test")
        post = next(subreddit.new(limit=1))

        print(f"✓ Reddit API 连接成功")
        print(f"  测试帖子: {post.title[:50]}...")
        return True

    except Exception as e:
        print(f"❌ Reddit API 连接失败: {e}")
        return False


def test_kimi_connection():
    """测试 Kimi API 连接"""
    print()
    print("=" * 60)
    print("测试 Kimi API 连接")
    print("=" * 60)

    if not kimi_api_key:
        print("❌ 缺少 Kimi API Key，跳过测试")
        return False

    try:
        from openai import OpenAI

        client = OpenAI(
            api_key=kimi_api_key,
            base_url=kimi_base_url
        )

        # 发送简单测试请求
        response = client.chat.completions.create(
            model="kimi-k2.5",
            messages=[
                {"role": "user", "content": "你好，请回复'测试成功'"}
            ],
            max_tokens=50
        )

        reply = response.choices[0].message.content
        print(f"✓ Kimi API 连接成功")
        print(f"  回复: {reply[:50]}...")
        return True

    except Exception as e:
        print(f"❌ Kimi API 连接失败: {e}")
        return False


if __name__ == "__main__":
    reddit_ok = test_reddit_connection()
    kimi_ok = test_kimi_connection()

    print()
    print("=" * 60)
    print("测试结果汇总")
    print("=" * 60)

    if reddit_ok and kimi_ok:
        print("✅ 所有配置正确，可以运行主程序!")
        print()
        print("运行示例:")
        print("  python main.py --subreddit AskReddit")
        sys.exit(0)
    else:
        print("❌ 配置有问题，请检查环境变量")
        if not reddit_ok:
            print("  - Reddit API 配置失败")
        if not kimi_ok:
            print("  - Kimi API 配置失败")
        print()
        print("请按照以下步骤配置:")
        print("1. 复制 .env.example 为 .env")
        print("2. 在 .env 文件中填入你的 API 密钥")
        sys.exit(1)
