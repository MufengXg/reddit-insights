#!/usr/bin/env python3
"""
Reddit Insights Skill 测试套件

运行所有测试: python test_skill.py
运行特定测试: python test_skill.py TestSkill.test_config_validation
"""

import os
import sys
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

# 确保可以导入项目模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import SkillConfig, RedditConfig, KimiConfig, FetchConfig
from image_downloader import ImageDownloader
from report_generator import ReportGenerator


class TestConfig(unittest.TestCase):
    """配置模块测试"""

    def test_reddit_config_from_env(self):
        """测试 Reddit 配置从环境变量读取"""
        with patch.dict(os.environ, {
            'REDDIT_CLIENT_ID': 'test_client_id',
            'REDDIT_CLIENT_SECRET': 'test_client_secret',
            'REDDIT_USER_AGENT': 'test_agent'
        }):
            config = RedditConfig()
            self.assertEqual(config.client_id, 'test_client_id')
            self.assertEqual(config.client_secret, 'test_client_secret')
            self.assertEqual(config.user_agent, 'test_agent')
            self.assertTrue(config.is_valid())

    def test_reddit_config_invalid(self):
        """测试 Reddit 配置无效情况"""
        with patch.dict(os.environ, {}, clear=True):
            config = RedditConfig()
            self.assertFalse(config.is_valid())

    def test_kimi_config_from_env(self):
        """测试 Kimi 配置从环境变量读取"""
        with patch.dict(os.environ, {
            'KIMI_API_KEY': 'test_api_key',
            'KIMI_BASE_URL': 'https://test.moonshot.cn/v1'
        }):
            config = KimiConfig()
            self.assertEqual(config.api_key, 'test_api_key')
            self.assertEqual(config.base_url, 'https://test.moonshot.cn/v1')
            self.assertTrue(config.is_valid())

    def test_skill_config_validation(self):
        """测试 Skill 配置验证"""
        # 测试无效配置
        with patch.dict(os.environ, {}, clear=True):
            config = SkillConfig()
            is_valid, errors = config.validate()
            self.assertFalse(is_valid)
            self.assertEqual(len(errors), 2)  # Reddit 和 Kimi 都无效

        # 测试有效配置
        with patch.dict(os.environ, {
            'REDDIT_CLIENT_ID': 'test_id',
            'REDDIT_CLIENT_SECRET': 'test_secret',
            'KIMI_API_KEY': 'test_key'
        }):
            config = SkillConfig()
            is_valid, errors = config.validate()
            self.assertTrue(is_valid)
            self.assertEqual(len(errors), 0)


class TestImageDownloader(unittest.TestCase):
    """图片下载模块测试"""

    def setUp(self):
        """测试前准备"""
        self.downloader = ImageDownloader(save_dir="test_images", max_size_mb=5)

    def tearDown(self):
        """测试后清理"""
        # 清理测试目录
        test_dir = Path("test_images")
        if test_dir.exists():
            import shutil
            shutil.rmtree(test_dir)

    def test_is_image_post_with_direct_url(self):
        """测试识别直接图片链接"""
        mock_post = Mock()

        # 测试 Reddit 托管图片
        mock_post.url = "https://i.redd.it/abc123.jpg"
        self.assertTrue(self.downloader.is_image_post(mock_post))

        # 测试普通图片链接
        mock_post.url = "https://example.com/image.png"
        self.assertTrue(self.downloader.is_image_post(mock_post))

        # 测试非图片链接
        mock_post.url = "https://example.com/article"
        mock_post.preview = None
        mock_post.media = None
        self.assertFalse(self.downloader.is_image_post(mock_post))

    def test_get_image_url_imgur(self):
        """测试 Imgur 链接转换"""
        mock_post = Mock()
        mock_post.url = "https://imgur.com/abc123"
        mock_post.preview = None
        mock_post.media = None

        url = self.downloader._get_image_url(mock_post)
        self.assertEqual(url, "https://imgur.com/abc123.jpg")

    def test_generate_filename(self):
        """测试文件名生成"""
        filename = self.downloader._generate_filename(
            post_id="abc123",
            url="https://example.com/image.png",
            subreddit="test",
            date_str="2024-04-22"
        )

        self.assertIn("test", filename)
        self.assertIn("2024-04-22", filename)
        self.assertIn("abc123", filename)
        self.assertTrue(filename.endswith(".png"))


class TestReportGenerator(unittest.TestCase):
    """报告生成模块测试"""

    def setUp(self):
        """测试前准备"""
        self.generator = ReportGenerator(save_dir="test_reports")
        self.test_posts = [
            {
                "id": "post1",
                "title": "Test Post 1",
                "author": "user1",
                "score": 100,
                "num_comments": 10,
                "created_datetime": "2024-04-22 10:00:00",
                "permalink": "https://reddit.com/r/test/comments/post1",
                "selftext": "This is a test post content.",
                "is_self": True,
                "has_image": False,
                "insight": "This is a test insight.",
                "comment_summary": "Test comment summary.",
                "comments": [
                    {
                        "author": "commenter1",
                        "body": "Great post!",
                        "score": 50
                    }
                ],
                "subreddit": "test"
            }
        ]
        self.test_analysis = {
            "date_range": {"start": "2024-04-15", "end": "2024-04-22"},
            "summary": {
                "total_posts": 1,
                "total_comments": 1,
                "total_upvotes": 100,
                "average_upvotes": 100.0,
                "average_comments_per_post": 1.0,
                "posts_with_images": 0
            },
            "overview_insight": "Test overview insight."
        }
        self.test_image_paths = {"post1": None}

    def tearDown(self):
        """测试后清理"""
        test_dir = Path("test_reports")
        if test_dir.exists():
            import shutil
            shutil.rmtree(test_dir)

    def test_generate_report_structure(self):
        """测试报告结构"""
        report = self.generator.generate_report(
            subreddit="test",
            posts_data=self.test_posts,
            analysis=self.test_analysis,
            image_paths=self.test_image_paths
        )

        # 检查关键部分是否存在
        self.assertIn("# Reddit Insights - r/test", report)
        self.assertIn("## 📊 总体统计", report)
        self.assertIn("## 📝 本周话题综述", report)
        self.assertIn("## 🔥 热门帖子详情", report)
        self.assertIn("Test Post 1", report)

    def test_save_report(self):
        """测试报告保存"""
        report_content = "# Test Report"
        path = self.generator.save_report(
            subreddit="test",
            report_content=report_content,
            timestamp="20240422_120000"
        )

        self.assertTrue(Path(path).exists())
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        self.assertEqual(content, report_content)


class TestSkillIntegration(unittest.TestCase):
    """Skill 集成测试（需要 API 密钥）"""

    @unittest.skipUnless(
        os.getenv("REDDIT_CLIENT_ID") and os.getenv("REDDIT_CLIENT_SECRET"),
        "需要 Reddit API 凭据"
    )
    def test_reddit_fetcher_connection(self):
        """测试 Reddit API 连接"""
        from reddit_fetcher import RedditFetcher

        fetcher = RedditFetcher(
            client_id=os.getenv("REDDIT_CLIENT_ID"),
            client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
            user_agent=os.getenv("REDDIT_USER_AGENT", "reddit-insights-test/1.0")
        )

        # 测试获取少量帖子
        posts = fetcher.fetch_posts(
            subreddit_name="test",
            days_back=1,
            min_upvotes=0,
            max_posts=2
        )

        # 应该能获取到数据（test subreddit 通常有内容）
        self.assertIsInstance(posts, list)
        if posts:
            self.assertIn("id", posts[0])
            self.assertIn("title", posts[0])

    @unittest.skipUnless(
        os.getenv("KIMI_API_KEY"),
        "需要 Kimi API 密钥"
    )
    def test_kimi_analysis(self):
        """测试 Kimi API 分析"""
        from analyzer import Analyzer

        analyzer = Analyzer(
            api_key=os.getenv("KIMI_API_KEY"),
            base_url=os.getenv("KIMI_BASE_URL", "https://api.moonshot.cn/v1")
        )

        # 测试单帖子综述生成
        test_post = {
            "id": "test123",
            "title": "What is the best Python library for HTTP requests?",
            "selftext": "I'm looking for recommendations on the best Python library for making HTTP requests. I've heard of requests, httpx, and aiohttp. What do you recommend?",
            "score": 50,
            "num_comments": 10,
            "permalink": "https://reddit.com/r/test/comments/test123",
            "created_datetime": "2024-04-22 10:00:00",
            "comments": [
                {"author": "user1", "body": "requests is the most popular and easy to use.", "score": 20},
                {"author": "user2", "body": "httpx is great because it supports both sync and async.", "score": 15}
            ],
            "subreddit": "test"
        }

        insight = analyzer._generate_post_insight(test_post)
        self.assertIsNotNone(insight)
        self.assertTrue(len(insight) > 0)


class TestMainFunction(unittest.TestCase):
    """主函数测试"""

    @patch.dict(os.environ, {
        'REDDIT_CLIENT_ID': 'test_id',
        'REDDIT_CLIENT_SECRET': 'test_secret',
        'KIMI_API_KEY': 'test_key'
    })
    @patch('main.RedditFetcher')
    @patch('main.Analyzer')
    @patch('main.ImageDownloader')
    @patch('main.ReportGenerator')
    def test_run_skill_success(self, mock_report_gen, mock_img_downloader, mock_analyzer, mock_fetcher):
        """测试 Skill 成功执行流程"""
        from main import run_skill

        # 设置 mock
        mock_fetcher_instance = MagicMock()
        mock_fetcher_instance.fetch_posts_with_comments.return_value = [
            {
                "id": "post1",
                "title": "Test Post",
                "score": 100,
                "num_comments": 10,
                "created_datetime": "2024-04-22 10:00:00",
                "permalink": "https://reddit.com/r/test/comments/post1",
                "selftext": "Test content",
                "is_self": True,
                "comments": [],
                "subreddit": "test"
            }
        ]
        mock_fetcher.return_value = mock_fetcher_instance

        mock_analyzer_instance = MagicMock()
        mock_analyzer_instance.analyze_posts.return_value = {
            "date_range": {"start": "2024-04-15", "end": "2024-04-22"},
            "summary": {"total_posts": 1, "total_comments": 0, "total_upvotes": 100},
            "overview_insight": "Test insight"
        }
        mock_analyzer.return_value = mock_analyzer_instance

        mock_img_instance = MagicMock()
        mock_img_instance.download_images_batch.return_value = {}
        mock_img_downloader.return_value = mock_img_instance

        mock_report_instance = MagicMock()
        mock_report_instance.generate_report.return_value = "# Test Report"
        mock_report_instance.save_report.return_value = "test_report.md"
        mock_report_gen.return_value = mock_report_instance

        # 执行
        result = run_skill(subreddit="test", max_posts=1, download_images=False)

        # 验证
        self.assertTrue(result["success"])
        self.assertEqual(result["posts_count"], 1)


class TestImageDownloaderReal(unittest.TestCase):
    """图片下载实际测试（可选，会下载真实图片）"""

    @unittest.skip("跳过实际图片下载测试")
    def test_download_real_image(self):
        """测试下载真实图片（需要网络）"""
        downloader = ImageDownloader(save_dir="test_images_real")

        # 使用一个已知的公开图片 URL 进行测试
        test_url = "https://www.google.com/images/branding/googlelogo/1x/googlelogo_color_272x92dp.png"

        mock_post = Mock()
        mock_post.id = "test123"
        mock_post.url = test_url
        mock_post.preview = None
        mock_post.media = None

        path = downloader.download_image(mock_post, "test", "2024-04-22")

        if path:
            self.assertTrue(Path(path).exists())
            # 清理
            import shutil
            shutil.rmtree("test_images_real", ignore_errors=True)


def run_tests():
    """运行所有测试"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # 添加所有测试类
    suite.addTests(loader.loadTestsFromTestCase(TestConfig))
    suite.addTests(loader.loadTestsFromTestCase(TestImageDownloader))
    suite.addTests(loader.loadTestsFromTestCase(TestReportGenerator))
    suite.addTests(loader.loadTestsFromTestCase(TestSkillIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestMainFunction))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    # 如果直接运行，执行所有测试
    sys.exit(run_tests())
