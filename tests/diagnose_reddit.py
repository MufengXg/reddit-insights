#!/usr/bin/env python3
"""
Reddit API 诊断脚本
区分是认证问题(401)还是网络问题
"""

import os
import sys
import socket
import ssl
import urllib.request
import urllib.error

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


def test_basic_connectivity():
    """测试基础网络连接（不通过 API）"""
    print("=" * 70)
    print("第一步：测试基础网络连接")
    print("=" * 70)

    try:
        # 尝试访问 Reddit 主页
        req = urllib.request.Request(
            'https://www.reddit.com',
            headers={'User-Agent': 'Mozilla/5.0'}
        )
        with urllib.request.urlopen(req, timeout=10) as response:
            print(f"✓ 可以访问 Reddit 主页 (HTTP {response.status})")
            return True
    except urllib.error.HTTPError as e:
        if e.code == 403:
            print(f"⚠ 访问 Reddit 主页被拒绝 (403)")
            print("  这可能意味着你的 IP 被限制，需要使用代理")
            return False
        else:
            print(f"❌ HTTP 错误: {e.code}")
            return False
    except Exception as e:
        print(f"❌ 无法访问 Reddit: {e}")
        return False


def test_reddit_api_direct():
    """直接测试 Reddit API 端点"""
    print()
    print("=" * 70)
    print("第二步：测试 Reddit API 端点")
    print("=" * 70)

    client_id = os.getenv("REDDIT_CLIENT_ID", "")
    client_secret = os.getenv("REDDIT_CLIENT_SECRET", "")

    if not client_id or not client_secret:
        print("❌ 未设置 REDDIT_CLIENT_ID 或 REDDIT_CLIENT_SECRET")
        return None

    print(f"Client ID: {client_id[:8]}...")
    print(f"Client Secret: {client_secret[:8]}...")

    # 尝试直接获取 access token
    import base64
    import json

    auth_str = f"{client_id}:{client_secret}"
    auth_bytes = auth_str.encode('ascii')
    auth_b64 = base64.b64encode(auth_bytes).decode('ascii')

    headers = {
        'Authorization': f'Basic {auth_b64}',
        'Content-Type': 'application/x-www-form-urlencoded',
        'User-Agent': 'reddit-insights-diagnostics/1.0'
    }

    data = 'grant_type=client_credentials'

    try:
        req = urllib.request.Request(
            'https://www.reddit.com/api/v1/access_token',
            data=data.encode('ascii'),
            headers=headers,
            method='POST'
        )

        with urllib.request.urlopen(req, timeout=15) as response:
            result = json.loads(response.read().decode('utf-8'))

            if 'access_token' in result:
                print("✓ Reddit API 认证成功！")
                print(f"  Token 类型: {result.get('token_type', 'unknown')}")
                print(f"  过期时间: {result.get('expires_in', 'unknown')} 秒")
                return True
            else:
                print(f"❌ 认证响应异常: {result}")
                return False

    except urllib.error.HTTPError as e:
        error_body = e.read().decode('utf-8')
        print(f"❌ HTTP 错误 {e.code}")
        print(f"  错误详情: {error_body}")

        if e.code == 401:
            print()
            print("=" * 70)
            print("诊断结果：401 未授权错误")
            print("=" * 70)
            print("""
这可能是以下原因之一：

1. Client ID 或 Client Secret 错误
   - 请检查你的凭据是否正确复制
   - 注意：没有多余的空格或换行符

2. Reddit 应用类型不正确
   - 必须创建 "script" 类型的应用
   - 访问: https://www.reddit.com/prefs/apps

3. Reddit 账号被限制
   - 新注册的 Reddit 账号可能有 API 限制
   - 需要验证邮箱

排查步骤：
1. 访问 https://www.reddit.com/prefs/apps
2. 确认你看到的 Client ID (14字符) 和 Secret 与环境变量一致
3. 确认应用类型是 "script"
4. 重新生成 Secret 试试
            """)
        return False

    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return False


def test_with_praw():
    """使用 PRAW 测试"""
    print()
    print("=" * 70)
    print("第三步：使用 PRAW 测试")
    print("=" * 70)

    try:
        import praw

        client_id = os.getenv("REDDIT_CLIENT_ID", "")
        client_secret = os.getenv("REDDIT_CLIENT_SECRET", "")
        user_agent = os.getenv("REDDIT_USER_AGENT", "reddit-insights-diagnostics/1.0")

        if not client_id or not client_secret:
            print("❌ 缺少 Reddit API 凭据")
            return False

        reddit = praw.Reddit(
            client_id=client_id,
            client_secret=client_secret,
            user_agent=user_agent
        )

        print(f"✓ PRAW 客户端初始化成功")
        print(f"  只读模式: {reddit.read_only}")

        # 尝试获取一个 subreddit
        print("\n  尝试获取 r/test 的信息...")
        subreddit = reddit.subreddit("test")

        # 获取基本信息
        print(f"  Subreddit 标题: {subreddit.title}")
        print(f"  订阅人数: {subreddit.subscribers}")

        # 尝试获取一个帖子
        post = next(subreddit.new(limit=1))
        print(f"✓ 成功获取帖子: {post.title[:50]}...")

        return True

    except Exception as e:
        print(f"❌ PRAW 测试失败: {e}")
        return False


def main():
    print("\n" + "=" * 70)
    print("Reddit API 诊断工具")
    print("=" * 70)
    print()
    print("此脚本将帮助你区分是网络问题还是认证配置问题")
    print()

    # 运行所有测试
    network_ok = test_basic_connectivity()
    auth_ok = test_reddit_api_direct()
    praw_ok = test_with_praw()

    # 总结
    print()
    print("=" * 70)
    print("诊断总结")
    print("=" * 70)

    if auth_ok:
        print("✅ Reddit API 配置正确！")
        print()
        print("你可以正常使用 main.py:")
        print("  python main.py --subreddit AskReddit")
    elif not network_ok:
        print("❌ 网络连接问题")
        print()
        print("你的网络无法访问 Reddit，需要：")
        print("1. 使用 VPN/代理")
        print("2. 在 .env 文件中添加代理配置")
    elif auth_ok == False:
        print("❌ 认证配置错误 (401)")
        print()
        print("你的 Client ID 或 Client Secret 不正确，请：")
        print("1. 访问 https://www.reddit.com/prefs/apps")
        print("2. 重新检查并复制正确的凭据")
        print("3. 确保应用类型是 'script'")
    else:
        print("⚠ 诊断结果不确定")
        print()
        print("请检查上述测试输出获取更多信息")

    print()


if __name__ == "__main__":
    main()
