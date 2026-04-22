#!/usr/bin/env python3
"""
内容分析模块
集成 Kimi API 进行智能总结
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
from openai import OpenAI


class Analyzer:
    """内容分析器 - 集成 Kimi K2.5"""

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.moonshot.cn/v1",
        model: str = "kimi-k2.5",
        temperature: float = 1.0,  # kimi-k2.5 只支持 temperature=1
        max_tokens: int = 4096
    ):
        """
        初始化分析器

        Args:
            api_key: Kimi API Key
            base_url: Kimi API Base URL
            model: 模型名称
            temperature: 温度参数
            max_tokens: 最大 token 数
        """
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url
        )
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        print(f"✓ 分析器已初始化 (模型: {model})")

    def _call_kimi(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        调用 Kimi API

        Args:
            prompt: 用户提示词
            system_prompt: 系统提示词

        Returns:
            Kimi 的回复文本
        """
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )

            return response.choices[0].message.content.strip()

        except Exception as e:
            print(f"⚠ Kimi API 调用失败: {e}")
            return "[分析生成失败]"

    def analyze_posts(
        self,
        posts: List[Dict[str, Any]],
        start_date: str,
        end_date: str
    ) -> Dict[str, Any]:
        """
        分析帖子内容，使用 Kimi 生成智能总结

        Args:
            posts: 帖子列表
            start_date: 开始日期
            end_date: 结束日期

        Returns:
            分析结果字典
        """
        if not posts:
            return {"error": "没有帖子可分析"}

        print(f"\n开始分析 {len(posts)} 个帖子...")

        # 基础统计
        total_posts = len(posts)
        total_comments = sum(len(post.get('comments', [])) for post in posts)
        total_upvotes = sum(post['score'] for post in posts)
        avg_upvotes = total_upvotes / total_posts if total_posts > 0 else 0
        posts_with_images = sum(1 for p in posts if p.get('has_image', False))

        # 为每个帖子生成分析和综述
        print("  使用 Kimi 分析每个帖子...")
        for i, post in enumerate(posts, 1):
            print(f"    [{i}/{len(posts)}] 分析: {post['title'][:40]}...")
            post['insight'] = self._generate_post_insight(post)
            post['comment_summary'] = self._generate_comment_summary(post)

        # 生成整体趋势综述
        print("  生成整体趋势综述...")
        overview_insight = self._generate_overview_insight(posts)

        analysis = {
            'date_range': {
                'start': start_date,
                'end': end_date
            },
            'summary': {
                'total_posts': total_posts,
                'total_comments': total_comments,
                'total_upvotes': total_upvotes,
                'average_upvotes': round(avg_upvotes, 2),
                'average_comments_per_post': round(total_comments / total_posts, 2) if total_posts > 0 else 0,
                'posts_with_images': posts_with_images
            },
            'overview_insight': overview_insight,
            'top_posts': [
                {
                    'title': post['title'],
                    'score': post['score'],
                    'num_comments': post['num_comments'],
                    'permalink': post['permalink'],
                    'insight': post.get('insight', '')
                }
                for post in sorted(posts, key=lambda x: x['score'], reverse=True)[:5]
            ],
        }

        print("✓ 分析完成")
        return analysis

    def _generate_post_insight(self, post: Dict[str, Any]) -> str:
        """
        为单个帖子生成内容综述
        """
        system_prompt = """你是一个专业的 Reddit 内容分析助手。
请用 2-3 句话简洁总结这个帖子的核心内容和观点。
总结要客观、准确，突出帖子的主要信息和讨论焦点。"""

        title = post.get('title', '')
        selftext = post.get('selftext', '')[:1000]  # 限制长度

        content = f"标题: {title}\n"
        if selftext:
            content += f"内容: {selftext}\n"

        prompt = f"""请总结以下 Reddit 帖子的核心内容：

{content}

请用中文给出简洁的总结。"""

        return self._call_kimi(prompt, system_prompt)

    def _generate_comment_summary(self, post: Dict[str, Any]) -> str:
        """
        为帖子的高赞评论生成观点总结
        """
        system_prompt = """你是一个专业的 Reddit 评论分析助手。
请分析评论中的主要观点和讨论趋势，用 2-3 句话总结。
关注不同观点的分布和讨论的焦点。"""

        comments = post.get('comments', [])
        if not comments:
            return "暂无评论"

        # 选择高赞评论
        top_comments = sorted(
            comments,
            key=lambda x: x.get('score', 0),
            reverse=True
        )[:5]

        comments_text = ""
        for i, c in enumerate(top_comments, 1):
            body = c.get('body', '')[:300]
            score = c.get('score', 0)
            comments_text += f"{i}. [点赞 {score}] {body}\n"

        prompt = f"""以下是 Reddit 帖子 "{post['title']}" 的高赞评论，请总结评论中的主要观点：

{comments_text}

请用中文总结评论中的核心观点和讨论趋势。"""

        return self._call_kimi(prompt, system_prompt)

    def _generate_overview_insight(self, posts: List[Dict[str, Any]]) -> str:
        """
        生成整体趋势综述
        """
        system_prompt = """你是一个专业的社区趋势分析专家。
请分析多个 Reddit 帖子的主题和趋势，总结本周该社区的热门话题和讨论焦点。
分析要客观、有洞察力，指出话题之间的关联和变化趋势。"""

        # 构建帖子列表
        posts_summary = ""
        for i, post in enumerate(posts[:10], 1):
            title = post.get('title', '')
            score = post.get('score', 0)
            insight = post.get('insight', '')
            posts_summary += f"{i}. {title} (点赞: {score})\n"
            if insight:
                posts_summary += f"   内容: {insight[:100]}...\n"

        subreddit = posts[0].get('subreddit', 'Unknown') if posts else 'Unknown'

        prompt = f"""请分析 r/{subreddit} 社区本周的热门话题趋势：

以下是本周最热门的帖子列表：

{posts_summary}

请用中文总结：
1. 本周的主要话题类别和趋势
2. 社区关注的焦点是什么
3. 有哪些值得注意的讨论主题"""

        return self._call_kimi(prompt, system_prompt)

    def generate_insights(self, analysis: Dict[str, Any]) -> str:
        """
        生成 insights 文本（兼容旧版，实际使用 Markdown 报告）
        """
        summary = analysis.get('summary', {})
        overview = analysis.get('overview_insight', '')
        top_posts = analysis.get('top_posts', [])

        insights = []
        insights.append("=" * 80)
        insights.append("Reddit Insights 分析报告")
        insights.append("=" * 80)
        insights.append("")

        insights.append("## 总体统计")
        insights.append(f"- 帖子总数: {summary.get('total_posts', 0)}")
        insights.append(f"- 评论总数: {summary.get('total_comments', 0)}")
        insights.append(f"- 总点赞数: {summary.get('total_upvotes', 0)}")
        insights.append(f"- 平均点赞数: {summary.get('average_upvotes', 0)}")
        insights.append("")

        if overview:
            insights.append("## 趋势综述")
            insights.append(overview)
            insights.append("")

        insights.append("## 热门帖子")
        for i, post in enumerate(top_posts, 1):
            insights.append(f"{i}. {post['title'][:70]}")
            insights.append(f"   点赞: {post['score']} | 评论: {post['num_comments']} | {post['permalink']}")
            if post.get('insight'):
                insights.append(f"   综述: {post['insight'][:100]}...")
        insights.append("")

        insights.append("=" * 80)

        return "\n".join(insights)
