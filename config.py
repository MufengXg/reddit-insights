"""
配置管理模块
"""
import os
from dataclasses import dataclass, field
from typing import List

# 尝试加载 .env 文件
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


@dataclass
class RedditConfig:
    """Reddit API 配置"""
    client_id: str = ""
    client_secret: str = ""
    user_agent: str = ""

    def __post_init__(self):
        if not self.client_id:
            self.client_id = os.getenv("REDDIT_CLIENT_ID", "")
        if not self.client_secret:
            self.client_secret = os.getenv("REDDIT_CLIENT_SECRET", "")
        if not self.user_agent:
            self.user_agent = os.getenv(
                "REDDIT_USER_AGENT",
                "reddit-insights/1.0 by reddit-insights"
            )

    def is_valid(self) -> bool:
        return bool(self.client_id and self.client_secret)


@dataclass
class KimiConfig:
    """Kimi API 配置"""
    api_key: str = ""
    base_url: str = "https://api.moonshot.cn/v1"
    model: str = "kimi-k2.5"
    temperature: float = 1.0  # kimi-k2.5 只支持 temperature=1
    max_tokens: int = 4096

    def __post_init__(self):
        if not self.api_key:
            self.api_key = os.getenv("KIMI_API_KEY", "")
        env_base_url = os.getenv("KIMI_BASE_URL", "")
        if env_base_url:
            self.base_url = env_base_url

    def is_valid(self) -> bool:
        return bool(self.api_key)


@dataclass
class FetchConfig:
    """数据获取配置"""
    days_back: int = 7
    max_posts: int = 10
    min_upvotes: int = 5
    max_comments_per_post: int = 20
    min_comment_upvotes: int = 3


@dataclass
class ImageConfig:
    """图片下载配置"""
    enabled: bool = True
    save_dir: str = "images"
    max_image_size_mb: int = 10
    supported_formats: List[str] = field(
        default_factory=lambda: ["jpg", "jpeg", "png", "gif", "webp"]
    )


@dataclass
class OutputConfig:
    """输出配置"""
    format: str = "markdown"
    save_dir: str = "reports"
    include_raw_data: bool = True


@dataclass
class SkillConfig:
    """Skill 总配置"""
    reddit: RedditConfig = field(default_factory=RedditConfig)
    kimi: KimiConfig = field(default_factory=KimiConfig)
    fetch: FetchConfig = field(default_factory=FetchConfig)
    images: ImageConfig = field(default_factory=ImageConfig)
    output: OutputConfig = field(default_factory=OutputConfig)

    def validate(self) -> tuple[bool, List[str]]:
        """验证配置是否有效，返回 (是否有效, 错误信息列表)"""
        errors = []

        if not self.reddit.is_valid():
            errors.append("Reddit API 配置无效：缺少 CLIENT_ID 或 CLIENT_SECRET")

        if not self.kimi.is_valid():
            errors.append("Kimi API 配置无效：缺少 KIMI_API_KEY")

        return len(errors) == 0, errors
