"""Application configuration for ShuShu AI."""

from dataclasses import dataclass, field


@dataclass
class Settings:
    """Application settings."""

    app_name: str = "ShuShu AI"
    version: str = "0.1.0"
    description: str = "紫微斗数飞宫证明系统"
    cors_origins: list[str] = field(
        default_factory=lambda: ["http://localhost:5173", "http://127.0.0.1:5173"]
    )
    api_prefix: str = "/api"
    debug: bool = True


settings = Settings()
