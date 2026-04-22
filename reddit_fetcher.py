#!/usr/bin/env python3
"""
Reddit 数据获取模块
"""

import praw
from datetime import datetime, timedelta
from typing import List, Dict, Any


class RedditFetcher:
    """Reddit 数据获取器"""
    
    def __init__(self, client_id: str, client_secret: str, user_agent: str):
        """
        初始化 Reddit 客户端
        
        Args:
            client_id: Reddit API client ID
            client_secret: Reddit API client secret
            user_agent: User agent 字符串
        """
        self.reddit = praw.Reddit(
            client_id=client_id,
            client_secret=client_secret,
            user_agent=user_agent
        )
        print(f"✓ Reddit 客户端已初始化 (只读模式: {self.reddit.read_only})")
    
    def fetch_posts(
        self,
        subreddit_name: str,
        days_back: int = 7,
        min_upvotes: int = 10,
        max_posts: int = 50
    ) -> List[Dict[str, Any]]:
        """
        获取符合条件的帖子
        
        Args:
            subreddit_name: subreddit 名称
            days_back: 获取多少天前的帖子
            min_upvotes: 最小点赞数
            max_posts: 最多获取多少个帖子
        
        Returns:
            帖子列表，每个帖子是一个字典
        """
        print(f"\n正在从 r/{subreddit_name} 获取帖子...")
        print(f"过滤条件: 近 {days_back} 天，点赞数 >= {min_upvotes}，最多 {max_posts} 个帖子")
        
        subreddit = self.reddit.subreddit(subreddit_name)
        cutoff_time = datetime.utcnow() - timedelta(days=days_back)
        cutoff_timestamp = cutoff_time.timestamp()
        
        posts_data = []
        
        # 获取帖子
        for post in subreddit.new(limit=None):
            # 检查时间
            if post.created_utc < cutoff_timestamp:
                break
            
            # 检查点赞数
            if post.score >= min_upvotes:
                post_data = {
                    'id': post.id,
                    'title': post.title,
                    'author': str(post.author) if post.author else '[deleted]',
                    'score': post.score,
                    'upvote_ratio': post.upvote_ratio,
                    'num_comments': post.num_comments,
                    'created_utc': post.created_utc,
                    'created_datetime': datetime.fromtimestamp(post.created_utc).strftime('%Y-%m-%d %H:%M:%S'),
                    'url': post.url,
                    'permalink': f"https://reddit.com{post.permalink}",
                    'selftext': post.selftext,
                    'is_self': post.is_self,
                    'link_flair_text': post.link_flair_text,
                }
                posts_data.append(post_data)
                
                if len(posts_data) >= max_posts:
                    break
        
        print(f"✓ 成功获取 {len(posts_data)} 个符合条件的帖子")
        return posts_data
    
    def fetch_comments(
        self,
        post_id: str,
        max_comments: int = 50,
        min_upvotes: int = 0
    ) -> List[Dict[str, Any]]:
        """
        获取指定帖子的评论

        Args:
            post_id: 帖子 ID
            max_comments: 最多获取多少条评论
            min_upvotes: 最小点赞数过滤（只返回点赞数 >= 此值的评论）

        Returns:
            评论列表，每条评论是一个字典
        """
        submission = self.reddit.submission(id=post_id)

        # 展开所有 "更多评论" 链接
        submission.comments.replace_more(limit=0)

        comments_data = []

        for comment in submission.comments.list():
            if hasattr(comment, 'body'):  # 确保是评论而不是 MoreComments 对象
                # 应用点赞数过滤
                if comment.score < min_upvotes:
                    continue

                comment_data = {
                    'id': comment.id,
                    'author': str(comment.author) if comment.author else '[deleted]',
                    'body': comment.body,
                    'score': comment.score,
                    'created_utc': comment.created_utc,
                    'created_datetime': datetime.fromtimestamp(comment.created_utc).strftime('%Y-%m-%d %H:%M:%S'),
                    'is_submitter': comment.is_submitter,
                    'parent_id': comment.parent_id,
                }
                comments_data.append(comment_data)

                if len(comments_data) >= max_comments:
                    break

        # 按点赞数排序（从高到低）
        comments_data.sort(key=lambda x: x['score'], reverse=True)

        return comments_data
    
    def fetch_posts_with_comments(
        self,
        subreddit_name: str,
        days_back: int = 7,
        min_upvotes: int = 10,
        max_posts: int = 50,
        max_comments_per_post: int = 50,
        min_comment_upvotes: int = 0
    ) -> List[Dict[str, Any]]:
        """
        获取帖子及其评论

        Args:
            subreddit_name: subreddit 名称
            days_back: 获取多少天前的帖子
            min_upvotes: 最小点赞数
            max_posts: 最多获取多少个帖子
            max_comments_per_post: 每个帖子最多获取多少条评论
            min_comment_upvotes: 评论最小点赞数过滤

        Returns:
            包含帖子和评论的列表
        """
        posts = self.fetch_posts(subreddit_name, days_back, min_upvotes, max_posts)

        print(f"\n正在获取 {len(posts)} 个帖子的评论...")

        for i, post in enumerate(posts, 1):
            print(f"  [{i}/{len(posts)}] 获取帖子评论: {post['title'][:50]}...")
            post['comments'] = self.fetch_comments(
                post['id'],
                max_comments=max_comments_per_post,
                min_upvotes=min_comment_upvotes
            )
            print(f"    ✓ 获取了 {len(post['comments'])} 条评论")

        print(f"✓ 完成所有数据获取")
        return posts
