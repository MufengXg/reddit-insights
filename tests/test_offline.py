#!/usr/bin/env python3
"""
离线测试模式 - 使用模拟数据测试 Kimi 分析和报告生成功能
"""

import os
import sys
from datetime import datetime

# 尝试加载 .env 文件
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


def create_mock_posts():
    """创建模拟帖子数据"""
    return [
        {
            "id": "mock1",
            "title": "What is the best Python library for data analysis?",
            "author": "data_enthusiast",
            "score": 856,
            "num_comments": 124,
            "created_utc": 1713772800,
            "created_datetime": "2024-04-22 10:00:00",
            "url": "https://reddit.com/r/python/comments/mock1",
            "permalink": "https://reddit.com/r/python/comments/mock1",
            "selftext": "I'm starting a new project and need to analyze large datasets. Should I use pandas, polars, or something else? Looking for recommendations from experienced data scientists.",
            "is_self": True,
            "link_flair_text": "Discussion",
            "has_image": False,
            "comments": [
                {
                    "id": "c1",
                    "author": "data_scientist_42",
                    "body": "Pandas is still the industry standard. It has the best ecosystem and documentation. Polars is faster but the ecosystem is still maturing.",
                    "score": 234,
                    "created_utc": 1713776400,
                    "created_datetime": "2024-04-22 11:00:00",
                    "is_submitter": False
                },
                {
                    "id": "c2",
                    "author": "rustacean_dev",
                    "body": "If performance matters, definitely go with Polars. It's written in Rust and can be 10-100x faster than pandas for large datasets.",
                    "score": 189,
                    "created_utc": 1713778200,
                    "created_datetime": "2024-04-22 11:30:00",
                    "is_submitter": False
                },
                {
                    "id": "c3",
                    "author": "beginner_py",
                    "body": "As a beginner, I found pandas much easier to learn. The API is very intuitive and there are tons of tutorials.",
                    "score": 156,
                    "created_utc": 1713780000,
                    "created_datetime": "2024-04-22 12:00:00",
                    "is_submitter": False
                }
            ],
            "subreddit": "python"
        },
        {
            "id": "mock2",
            "title": "Just released my first open source project!",
            "author": "opensource_newbie",
            "score": 643,
            "num_comments": 89,
            "created_utc": 1713686400,
            "created_datetime": "2024-04-21 08:00:00",
            "url": "https://github.com/example/project",
            "permalink": "https://reddit.com/r/programming/comments/mock2",
            "selftext": "Hi everyone! After 6 months of work, I've finally released my first open source Python library for automated data validation. Would love to get your feedback!",
            "is_self": False,
            "link_flair_text": "Showcase",
            "has_image": True,
            "comments": [
                {
                    "id": "c4",
                    "author": "senior_dev",
                    "body": "Congratulations on your first release! The README looks great. Consider adding some usage examples and a contributing guide.",
                    "score": 145,
                    "created_utc": 1713690000,
                    "created_datetime": "2024-04-21 09:00:00",
                    "is_submitter": False
                },
                {
                    "id": "c5",
                    "author": "maintainer_jane",
                    "body": "Great work! One suggestion: add GitHub Actions for CI/CD. It will help with automated testing when you get PRs.",
                    "score": 98,
                    "created_utc": 1713693600,
                    "created_datetime": "2024-04-21 10:00:00",
                    "is_submitter": False
                }
            ],
            "subreddit": "programming"
        },
        {
            "id": "mock3",
            "title": "AI-generated code: helpful or harmful?",
            "author": "ai_critic",
            "score": 523,
            "num_comments": 201,
            "created_utc": 1713600000,
            "created_datetime": "2024-04-20 06:00:00",
            "url": "https://reddit.com/r/programming/comments/mock3",
            "permalink": "https://reddit.com/r/programming/comments/mock3",
            "selftext": "I've been using GitHub Copilot for 3 months now. While it boosts productivity, I'm worried junior developers are becoming too dependent on AI. What are your thoughts?",
            "is_self": True,
            "link_flair_text": "Discussion",
            "has_image": False,
            "comments": [
                {
                    "id": "c6",
                    "author": "tech_lead_mike",
                    "body": "It's a tool like any other. The key is teaching juniors to understand the code, not just copy-paste. Code reviews become even more important.",
                    "score": 312,
                    "created_utc": 1713603600,
                    "created_datetime": "2024-04-20 07:00:00",
                    "is_submitter": False
                },
                {
                    "id": "c7",
                    "author": "cs_student",
                    "body": "As a student, I find AI helpful for learning patterns. But I make sure to understand every line before using it. It's like having a mentor available 24/7.",
                    "score": 201,
                    "created_utc": 1713607200,
                    "created_datetime": "2024-04-20 08:00:00",
                    "is_submitter": False
                }
            ],
            "subreddit": "programming"
        }
    ]


def test_with_mock_data():
    """使用模拟数据测试完整流程"""
    print("=" * 80)
    print("Reddit Insights - 离线测试模式（使用模拟数据）")
    print("=" * 80)
    print()

    # 检查 Kimi API 配置
    kimi_api_key = os.getenv("KIMI_API_KEY")
    if not kimi_api_key:
        print("❌ 错误: 未设置 KIMI_API_KEY")
        print("请在 .env 文件中添加你的 Kimi API Key")
        return False

    print(f"✓ Kimi API Key: {kimi_api_key[:12]}...")
    print()

    # 创建模拟数据
    print("🔄 创建模拟数据...")
    posts = create_mock_posts()
    print(f"✓ 创建了 {len(posts)} 个模拟帖子")
    print()

    # 测试分析模块
    print("🔄 测试 Kimi AI 分析...")
    try:
        from analyzer import Analyzer
        from report_generator import ReportGenerator

        analyzer = Analyzer(
            api_key=kimi_api_key,
            base_url=os.getenv("KIMI_BASE_URL", "https://api.moonshot.cn/v1")
        )

        analysis = analyzer.analyze_posts(
            posts=posts,
            start_date="2024-04-20",
            end_date="2024-04-22"
        )

        print("✓ 分析完成")
        print()

        # 测试报告生成
        print("🔄 生成报告...")
        report_gen = ReportGenerator(save_dir="test_reports")

        # 模拟图片路径
        image_paths = {"mock1": None, "mock2": "test_images/python/mock.png", "mock3": None}

        report_content = report_gen.generate_report(
            subreddit="test_offline",
            posts_data=posts,
            analysis=analysis,
            image_paths=image_paths
        )

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_path = report_gen.save_report(
            subreddit="test_offline",
            report_content=report_content,
            timestamp=timestamp
        )

        print(f"✓ 报告已保存: {report_path}")
        print()

        # 显示报告预览
        print("=" * 80)
        print("报告预览（前 2000 字符）")
        print("=" * 80)
        print(report_content[:2000])
        print("...")
        print()

        # 显示分析统计
        summary = analysis.get('summary', {})
        print("=" * 80)
        print("分析统计")
        print("=" * 80)
        print(f"帖子数: {summary.get('total_posts', 0)}")
        print(f"评论数: {summary.get('total_comments', 0)}")
        print(f"总点赞: {summary.get('total_upvotes', 0)}")
        print(f"平均点赞: {summary.get('average_upvotes', 0)}")
        print()

        if analysis.get('overview_insight'):
            print("整体综述:")
            print(analysis['overview_insight'][:500])
            print()

        print("=" * 80)
        print("✅ 离线测试成功！核心功能正常工作")
        print("=" * 80)
        print()
        print("注意: Reddit API 连接有问题，可能是网络限制")
        print("如需使用真实数据，请配置代理或 VPN")

        return True

    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_with_mock_data()
    sys.exit(0 if success else 1)
