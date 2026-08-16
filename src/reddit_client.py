from __future__ import annotations

import praw
from praw import Reddit

from .config import Settings


def build_reddit_client(settings: Settings) -> Reddit:
    """
    Create an application-only, read-only Reddit client.

    No Reddit username or password is required for the public-data
    collection implemented in this project.
    """
    reddit = praw.Reddit(
        client_id=settings.reddit_client_id,
        client_secret=settings.reddit_client_secret,
        user_agent=settings.reddit_user_agent,
        check_for_async=False,
    )
    reddit.read_only = True
    return reddit


def test_connection(reddit: Reddit) -> None:
    """
    Force a small public API request so invalid credentials fail immediately.
    """
    subreddit = reddit.subreddit("redditdev")
    next(iter(subreddit.new(limit=1)), None)
