from __future__ import annotations

from datetime import datetime, timezone
from typing import Iterable

from praw import Reddit
from praw.models import Comment, Submission

from .database import Database


VALID_SORTS = {"new", "hot", "top", "rising"}
VALID_TIME_FILTERS = {"hour", "day", "week", "month", "year", "all"}


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _submission_to_dict(submission: Submission, collected_utc: str) -> dict:
    return {
        "id": submission.id,
        "subreddit": str(submission.subreddit),
        "title": submission.title or "",
        "selftext": getattr(submission, "selftext", "") or "",
        "score": getattr(submission, "score", None),
        "upvote_ratio": getattr(submission, "upvote_ratio", None),
        "num_comments": getattr(submission, "num_comments", None),
        "created_utc": getattr(submission, "created_utc", None),
        "permalink": f"https://www.reddit.com{submission.permalink}",
        "url": getattr(submission, "url", None),
        "collected_utc": collected_utc,
    }


def _comment_to_dict(comment: Comment, collected_utc: str) -> dict:
    return {
        "id": comment.id,
        "post_id": comment.submission.id,
        "subreddit": str(comment.subreddit),
        "body": getattr(comment, "body", "") or "",
        "score": getattr(comment, "score", None),
        "created_utc": getattr(comment, "created_utc", None),
        "permalink": f"https://www.reddit.com{comment.permalink}",
        "collected_utc": collected_utc,
    }


def _get_listing(subreddit, sort: str, limit: int, time_filter: str):
    if sort == "new":
        return subreddit.new(limit=limit)
    if sort == "hot":
        return subreddit.hot(limit=limit)
    if sort == "rising":
        return subreddit.rising(limit=limit)
    if sort == "top":
        return subreddit.top(time_filter=time_filter, limit=limit)
    raise ValueError(f"Unsupported sort: {sort}")


def collect(
    reddit: Reddit,
    database: Database,
    subreddits: Iterable[str],
    *,
    sort: str = "new",
    post_limit: int = 25,
    comment_limit: int = 50,
    time_filter: str = "day",
) -> dict:
    if sort not in VALID_SORTS:
        raise ValueError(f"sort must be one of: {', '.join(sorted(VALID_SORTS))}")

    if time_filter not in VALID_TIME_FILTERS:
        raise ValueError(
            f"time_filter must be one of: {', '.join(sorted(VALID_TIME_FILTERS))}"
        )

    collected_posts = 0
    collected_comments = 0
    collected_utc = _now_iso()

    for subreddit_name in subreddits:
        subreddit = reddit.subreddit(subreddit_name)

        for submission in _get_listing(
            subreddit,
            sort=sort,
            limit=post_limit,
            time_filter=time_filter,
        ):
            database.upsert_post(
                _submission_to_dict(submission, collected_utc)
            )
            collected_posts += 1

            if comment_limit <= 0:
                database.commit()
                continue

            # Do not expand hidden MoreComments branches.
            submission.comments.replace_more(limit=0)

            count = 0
            for comment in submission.comments.list():
                if not isinstance(comment, Comment):
                    continue

                database.upsert_comment(
                    _comment_to_dict(comment, collected_utc)
                )
                collected_comments += 1
                count += 1

                if count >= comment_limit:
                    break

            database.commit()

    return {
        "posts": collected_posts,
        "comments": collected_comments,
        "database": str(database.path),
    }
