#!/usr/bin/env python3
"""
网络连接调试脚本
"""

import socket
import ssl
import urllib.request
import os

print("=" * 60)
print("网络连接诊断")
print("=" * 60)

# 1. 测试 DNS 解析
print("\n1. 测试 DNS 解析...")
try:
    ip = socket.gethostbyname('www.reddit.com')
    print(f"   ✓ Reddit IP: {ip}")
except Exception as e:
    print(f"   ❌ DNS 解析失败: {e}")

# 2. 测试 HTTPS 连接
print("\n2. 测试 HTTPS 连接...")
try:
    context = ssl.create_default_context()
    with socket.create_connection(('www.reddit.com', 443), timeout=10) as sock:
        with context.wrap_socket(sock, server_hostname='www.reddit.com') as ssock:
            print(f"   ✓ SSL 连接成功")
            print(f"   SSL 版本: {ssock.version()}")
except Exception as e:
    print(f"   ❌ SSL 连接失败: {e}")

# 3. 测试系统代理设置
print("\n3. 检查代理设置...")
proxy_vars = ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy']
has_proxy = False
for var in proxy_vars:
    value = os.getenv(var)
    if value:
        print(f"   {var}: {value}")
        has_proxy = True
if not has_proxy:
    print("   未设置代理")

# 4. 测试 urllib 访问
print("\n4. 测试 urllib 访问 Reddit...")
try:
    req = urllib.request.Request(
        'https://www.reddit.com',
        headers={'User-Agent': 'Mozilla/5.0'}
    )
    with urllib.request.urlopen(req, timeout=10) as response:
        print(f"   ✓ HTTP 状态: {response.status}")
except Exception as e:
    print(f"   ❌ 请求失败: {e}")

print("\n" + "=" * 60)
print("诊断建议:")
print("=" * 60)

if not has_proxy:
    print("""
如果你的网络需要代理才能访问 Reddit，请设置代理环境变量:

  export HTTPS_PROXY="http://your-proxy:port"

或者在 .env 文件中添加:
  HTTPS_PROXY=http://your-proxy:port
""")

print("""
如果是 SSL/TLS 问题，可以尝试:

1. 更新 Python 和 OpenSSL:
   brew install openssl

2. 使用 requests 库替代（PRAW 底层使用）

3. 禁用 SSL 验证（仅用于测试，不推荐长期使用）:
   在 test_setup.py 中临时添加:
   import ssl
   ssl._create_default_https_context = ssl._create_unverified_context
""")
