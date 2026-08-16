from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


class ConfigurationError(RuntimeError):
    pass


def _get_int(name: str, default: int) -> int:
    raw = os.getenv(name, str(default)).strip()
    try:
        value = int(raw)
    except ValueError as exc:
        raise ConfigurationError(f"{name} must be an integer, got: {raw!r}") from exc

    if value < 0:
        raise ConfigurationError(f"{name} must be >= 0")

    return value


def _get_subreddits() -> tuple[str, ...]:
    raw = os.getenv("REDDIT_SUBREDDITS", "wallstreetbets,stocks,investing")
    values = tuple(
        item.strip().removeprefix("r/")
        for item in raw.split(",")
        if item.strip()
    )

    if not values:
        raise ConfigurationError("REDDIT_SUBREDDITS cannot be empty.")

    return values


@dataclass(frozen=True)
class Settings:
    reddit_client_id: str
    reddit_client_secret: str
    reddit_user_agent: str
    subreddits: tuple[str, ...]
    post_limit: int
    comment_limit: int
    database_path: Path


def load_settings(require_credentials: bool = True) -> Settings:
    client_id = os.getenv("REDDIT_CLIENT_ID", "").strip()
    client_secret = os.getenv("REDDIT_CLIENT_SECRET", "").strip()
    user_agent = os.getenv("REDDIT_USER_AGENT", "").strip()

    if require_credentials:
        missing = []
        if not client_id:
            missing.append("REDDIT_CLIENT_ID")
        if not client_secret:
            missing.append("REDDIT_CLIENT_SECRET")
        if not user_agent:
            missing.append("REDDIT_USER_AGENT")

        if missing:
            joined = ", ".join(missing)
            raise ConfigurationError(
                "Reddit API credentials are not configured yet. "
                f"Missing: {joined}. "
                "Copy .env.example to .env and fill the values once Reddit approves the app."
            )

    database_path = Path(
        os.getenv("DATABASE_PATH", "data/reddit_data.sqlite3")
    )

    return Settings(
        reddit_client_id=client_id,
        reddit_client_secret=client_secret,
        reddit_user_agent=user_agent,
        subreddits=_get_subreddits(),
        post_limit=_get_int("REDDIT_POST_LIMIT", 25),
        comment_limit=_get_int("REDDIT_COMMENT_LIMIT", 50),
        database_path=database_path,
    )
