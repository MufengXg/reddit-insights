#!/usr/bin/env python3
"""
图片下载模块
负责下载 Reddit 帖子图片并保存到本地
"""

import os
import re
import requests
from pathlib import Path
from urllib.parse import urlparse
from typing import Optional, List
import hashlib


class ImageDownloader:
    """Reddit 帖子图片下载器"""

    def __init__(self, save_dir: str = "images", max_size_mb: int = 10):
        self.save_dir = Path(save_dir)
        self.max_size_bytes = max_size_mb * 1024 * 1024
        self.supported_formats = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def _get_image_url(self, post) -> Optional[str]:
        """
        从 Reddit 帖子中提取图片 URL

        Args:
            post: PRAW Submission 对象或字典

        Returns:
            图片 URL 或 None
        """
        # 兼容字典类型的帖子数据
        if isinstance(post, dict):
            url = post.get('url', '')
            preview = post.get('preview')
            media = post.get('media')
        else:
            # PRAW Submission 对象
            url = post.url
            preview = post.preview if hasattr(post, 'preview') else None
            media = post.media if hasattr(post, 'media') else None

        # 检查是否是直接图片链接
        parsed = urlparse(url)
        path_lower = parsed.path.lower()

        if any(path_lower.endswith(ext) for ext in self.supported_formats):
            return url

        # 情况 2: Reddit 托管的图片 (i.redd.it)
        if 'i.redd.it' in url or 'redditmedia.com' in url:
            return url

        # 情况 3: Imgur 图片
        if 'imgur.com' in url and '/gallery/' not in url and '/a/' not in url:
            # 转换 Imgur 链接为直接图片链接
            if not url.endswith(('.jpg', '.png', '.gif')):
                return f"{url}.jpg"
            return url

        # 情况 4: 帖子包含预览图
        if hasattr(post, 'preview') and post.preview:
            try:
                # 获取最高分辨率的预览图
                images = post.preview.get('images', [])
                if images:
                    source = images[0].get('source', {})
                    return source.get('url')
            except (KeyError, IndexError):
                pass

        # 情况 5: 帖子包含 media 信息
        if hasattr(post, 'media') and post.media:
            # Reddit 视频缩略图
            if isinstance(post.media, dict):
                reddit_video = post.media.get('reddit_video', {})
                if reddit_video:
                    thumbnail = reddit_video.get('thumbnail_url')
                    if thumbnail:
                        return thumbnail

        return None

    def _generate_filename(self, post_id: str, url: str, subreddit: str, date_str: str) -> str:
        """生成图片文件名"""
        parsed = urlparse(url)
        path = parsed.path

        # 提取扩展名
        ext = Path(path).suffix.lower()
        if ext not in self.supported_formats:
            ext = '.jpg'  # 默认扩展名

        # 生成文件名: subreddit_date_postid_hash.ext
        url_hash = hashlib.md5(url.encode()).hexdigest()[:8]
        filename = f"{subreddit}_{date_str}_{post_id}_{url_hash}{ext}"

        # 清理文件名中的非法字符
        filename = re.sub(r'[^\w\-\.]', '_', filename)

        return filename

    def _get_post_id(self, post) -> str:
        """获取帖子 ID，兼容字典和 PRAW 对象"""
        if isinstance(post, dict):
            return post.get('id', 'unknown')
        return post.id

    def _get_post_title(self, post) -> str:
        """获取帖子标题，兼容字典和 PRAW 对象"""
        if isinstance(post, dict):
            return post.get('title', 'Unknown')
        return post.title

    def download_image(self, post, subreddit: str, date_str: str) -> Optional[str]:
        """
        下载单个帖子的图片

        Args:
            post: PRAW Submission 对象或字典
            subreddit: subreddit 名称
            date_str: 日期字符串 (YYYY-MM-DD)

        Returns:
            本地图片路径或 None
        """
        image_url = self._get_image_url(post)
        if not image_url:
            return None

        try:
            # 创建保存目录
            save_path = self.save_dir / subreddit / date_str
            save_path.mkdir(parents=True, exist_ok=True)

            # 生成文件名
            post_id = self._get_post_id(post)
            filename = self._generate_filename(post_id, image_url, subreddit, date_str)
            file_path = save_path / filename

            # 如果文件已存在，直接返回
            if file_path.exists():
                return str(file_path)

            # 下载图片
            response = self.session.get(image_url, timeout=30, stream=True)
            response.raise_for_status()

            # 检查文件大小
            content_length = response.headers.get('content-length')
            if content_length and int(content_length) > self.max_size_bytes:
                print(f"  ⚠ 图片太大，跳过: {image_url}")
                return None

            # 保存图片
            with open(file_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

            return str(file_path)

        except Exception as e:
            print(f"  ⚠ 下载图片失败: {e}")
            return None

    def download_images_batch(
        self,
        posts: List,
        subreddit: str,
        date_str: str
    ) -> dict:
        """
        批量下载多个帖子的图片

        Args:
            posts: PRAW Submission 对象列表
            subreddit: subreddit 名称
            date_str: 日期字符串

        Returns:
            {post_id: local_path} 映射字典
        """
        results = {}

        print(f"\n开始下载 {len(posts)} 个帖子的图片...")

        for i, post in enumerate(posts, 1):
            post_title = self._get_post_title(post)
            post_id = self._get_post_id(post)
            print(f"  [{i}/{len(posts)}] 处理帖子: {post_title[:40]}...")

            image_path = self.download_image(post, subreddit, date_str)
            if image_path:
                results[post_id] = image_path
                print(f"    ✓ 图片已保存: {image_path}")
            else:
                results[post_id] = None

        downloaded = sum(1 for v in results.values() if v is not None)
        print(f"✓ 成功下载 {downloaded}/{len(posts)} 张图片")

        return results

    def is_image_post(self, post) -> bool:
        """检查帖子是否是图片帖子"""
        return self._get_image_url(post) is not None
