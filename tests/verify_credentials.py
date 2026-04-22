#!/usr/bin/env python3
"""
验证 Reddit API 凭据格式是否正确（不连接网络）
"""

import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


def verify_credentials():
    """验证凭据格式"""
    print("=" * 70)
    print("Reddit API 凭据格式验证")
    print("=" * 70)
    print()

    client_id = os.getenv("REDDIT_CLIENT_ID", "")
    client_secret = os.getenv("REDDIT_CLIENT_SECRET", "")
    user_agent = os.getenv("REDDIT_USER_AGENT", "")

    errors = []
    warnings = []

    # 检查 Client ID
    print("1. 检查 Client ID...")
    if not client_id:
        errors.append("REDDIT_CLIENT_ID 未设置")
    elif len(client_id) != 14:
        warnings.append(f"Client ID 长度不是 14 字符（当前 {len(client_id)} 字符）")
    if client_id and ' ' in client_id:
        errors.append("Client ID 包含空格")
    print(f"   长度: {len(client_id)} 字符")
    print(f"   值: {client_id[:10]}...")

    # 检查 Client Secret
    print("\n2. 检查 Client Secret...")
    if not client_secret:
        errors.append("REDDIT_CLIENT_SECRET 未设置")
    elif len(client_secret) < 20:
        warnings.append(f"Client Secret 似乎太短（当前 {len(client_secret)} 字符）")
    if client_secret and ' ' in client_secret:
        errors.append("Client Secret 包含空格")
    print(f"   长度: {len(client_secret)} 字符")
    print(f"   值: {client_secret[:10]}...")

    # 检查 User Agent
    print("\n3. 检查 User Agent...")
    if not user_agent:
        warnings.append("REDDIT_USER_AGENT 未设置，将使用默认值")
    elif 'by' not in user_agent.lower():
        warnings.append("User Agent 应该包含 'by 你的用户名'")
    print(f"   值: {user_agent}")

    # 显示结果
    print()
    print("=" * 70)
    if errors:
        print("❌ 发现错误:")
        for e in errors:
            print(f"   - {e}")

    if warnings:
        print("⚠️  警告:")
        for w in warnings:
            print(f"   - {w}")

    if not errors and not warnings:
        print("✅ 凭据格式看起来正确！")
        print()
        print("如果你遇到 401 错误，请前往:")
        print("  https://www.reddit.com/prefs/apps")
        print("重新确认你的凭据")
    elif not errors:
        print("✅ 凭据基本正确，但有一些警告")
    else:
        print()
        print("请检查你的 .env 文件配置")

    print("=" * 70)

    # 显示正确的凭据位置
    print()
    print("如何获取正确的凭据:")
    print("1. 访问 https://www.reddit.com/prefs/apps")
    print("2. 找到你创建的应用")
    print("3. Client ID 是应用名称下面的一串字符（14位）")
    print("4. Secret 需要点击 'edit' 后才能看到")


if __name__ == "__main__":
    verify_credentials()
