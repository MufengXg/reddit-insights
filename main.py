#!/usr/bin/env python3
"""
Reddit Insights Skill - OpenClaw 入口

使用示例：
    python main.py --subreddit AskReddit
    python main.py --subreddit technology --days 3 --posts 5
"""

import argparse
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

from config import SkillConfig
from reddit_fetcher import RedditFetcher
from analyzer import Analyzer
from image_downloader import ImageDownloader
from report_generator import ReportGenerator


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description="Reddit Insights - 分析 subreddit 热门内容"
    )
    parser.add_argument(
        "--subreddit", "-s",
        required=True,
        help="要分析的 subreddit 名称（不需要 r/ 前缀）"
    )
    parser.add_argument(
        "--days", "-d",
        type=int,
        default=7,
        help="获取最近 N 天的帖子（默认: 7）"
    )
    parser.add_argument(
        "--posts", "-p",
        type=int,
        default=10,
        help="最多获取多少个帖子（默认: 10）"
    )
    parser.add_argument(
        "--min-upvotes",
        type=int,
        default=5,
        help="最小点赞数过滤（默认: 5）"
    )
    parser.add_argument(
        "--output", "-o",
        default="reports",
        help="输出目录（默认: reports）"
    )
    parser.add_argument(
        "--no-images",
        action="store_true",
        help="不下载图片"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="同时输出 JSON 格式的原始数据"
    )

    return parser.parse_args()


def validate_config(config: SkillConfig) -> bool:
    """验证配置"""
    is_valid, errors = config.validate()

    if not is_valid:
        print("❌ 配置验证失败:")
        for error in errors:
            print(f"   - {error}")
        print("\n请设置以下环境变量:")
        print("   export REDDIT_CLIENT_ID='your_client_id'")
        print("   export REDDIT_CLIENT_SECRET='your_client_secret'")
        print("   export REDDIT_USER_AGENT='your_user_agent'")
        print("   export KIMI_API_KEY='your_kimi_api_key'")
        return False

    return True


def run_skill(
    subreddit: str,
    days_back: int = 7,
    max_posts: int = 10,
    min_upvotes: int = 5,
    output_dir: str = "reports",
    download_images: bool = True,
    save_json: bool = False
) -> dict:
    """
    运行 Reddit Insights Skill

    Args:
        subreddit: subreddit 名称
        days_back: 获取最近 N 天的帖子
        max_posts: 最多获取帖子数
        min_upvotes: 最小点赞数
        output_dir: 输出目录
        download_images: 是否下载图片
        save_json: 是否保存 JSON 数据

    Returns:
        执行结果字典
    """
    print("=" * 80)
    print("Reddit Insights Skill")
    print("=" * 80)
    print()

    # 加载和验证配置
    config = SkillConfig()
    if not validate_config(config):
        return {"success": False, "error": "配置验证失败"}

    # 计算日期范围
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days_back)
    date_str = end_date.strftime('%Y-%m-%d')

    print(f"📊 分析配置:")
    print(f"   Subreddit: r/{subreddit}")
    print(f"   时间范围: {start_date.strftime('%Y-%m-%d')} ~ {date_str}")
    print(f"   最大帖子数: {max_posts}")
    print(f"   最小点赞数: {min_upvotes}")
    print(f"   下载图片: {'是' if download_images else '否'}")
    print()

    try:
        # 1. 创建 Reddit 获取器并获取数据
        print("🔄 步骤 1/4: 获取 Reddit 数据...")
        fetcher = RedditFetcher(
            client_id=config.reddit.client_id,
            client_secret=config.reddit.client_secret,
            user_agent=config.reddit.user_agent
        )

        posts = fetcher.fetch_posts_with_comments(
            subreddit_name=subreddit,
            days_back=days_back,
            min_upvotes=min_upvotes,
            max_posts=max_posts,
            max_comments_per_post=config.fetch.max_comments_per_post,
            min_comment_upvotes=config.fetch.min_comment_upvotes
        )

        if not posts:
            print("⚠ 没有找到符合条件的帖子")
            return {"success": False, "error": "没有找到帖子"}

        print(f"✓ 获取了 {len(posts)} 个帖子")
        print()

        # 2. 下载图片
        image_paths = {}
        if download_images:
            print("🔄 步骤 2/4: 下载帖子图片...")
            image_downloader = ImageDownloader(
                save_dir=config.images.save_dir,
                max_size_mb=config.images.max_image_size_mb
            )
            image_paths = image_downloader.download_images_batch(
                posts=posts,
                subreddit=subreddit,
                date_str=date_str
            )

            # 标记有图片的帖子
            for post in posts:
                post['has_image'] = post['id'] in image_paths and image_paths[post['id']] is not None

            print()

        # 3. 使用 Kimi 分析
        print("🔄 步骤 3/4: 使用 Kimi AI 分析内容...")
        analyzer = Analyzer(
            api_key=config.kimi.api_key,
            base_url=config.kimi.base_url,
            model=config.kimi.model,
            temperature=config.kimi.temperature,
            max_tokens=config.kimi.max_tokens
        )

        analysis = analyzer.analyze_posts(
            posts=posts,
            start_date=start_date.strftime('%Y-%m-%d'),
            end_date=date_str
        )
        print()

        # 4. 生成报告
        print("🔄 步骤 4/4: 生成报告...")
        report_gen = ReportGenerator(save_dir=output_dir)

        report_content = report_gen.generate_report(
            subreddit=subreddit,
            posts_data=posts,
            analysis=analysis,
            image_paths=image_paths
        )

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_path = report_gen.save_report(
            subreddit=subreddit,
            report_content=report_content,
            timestamp=timestamp
        )

        print(f"✓ Markdown 报告已保存: {report_path}")

        # 可选：保存 JSON 数据
        json_path = None
        if save_json:
            raw_data = {
                'subreddit': subreddit,
                'date_range': analysis.get('date_range', {}),
                'posts': posts,
                'analysis': analysis,
                'image_paths': image_paths
            }
            json_path = report_gen.save_raw_data(
                subreddit=subreddit,
                data=raw_data,
                timestamp=timestamp
            )
            print(f"✓ JSON 数据已保存: {json_path}")

        print()
        print("=" * 80)
        print("✅ 分析完成!")
        print("=" * 80)

        return {
            "success": True,
            "report_path": report_path,
            "json_path": json_path,
            "summary": analysis.get('summary', {}),
            "posts_count": len(posts)
        }

    except Exception as e:
        print(f"\n❌ 执行失败: {e}")
        import traceback
        traceback.print_exc()
        return {"success": False, "error": str(e)}


def main():
    """主函数"""
    args = parse_args()

    result = run_skill(
        subreddit=args.subreddit,
        days_back=args.days,
        max_posts=args.posts,
        min_upvotes=args.min_upvotes,
        output_dir=args.output,
        download_images=not args.no_images,
        save_json=args.json
    )

    # 输出结果（JSON 格式，便于 OpenClaw 解析）
    print("\n📤 输出结果:")
    print(json.dumps(result, ensure_ascii=False, indent=2))

    return 0 if result.get("success") else 1


if __name__ == "__main__":
    sys.exit(main())
