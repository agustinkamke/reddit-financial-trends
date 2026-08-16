from __future__ import annotations

import sqlite3
from pathlib import Path


SCHEMA = """
PRAGMA journal_mode=WAL;

CREATE TABLE IF NOT EXISTS posts (
    id TEXT PRIMARY KEY,
    subreddit TEXT NOT NULL,
    title TEXT NOT NULL,
    selftext TEXT,
    score INTEGER,
    upvote_ratio REAL,
    num_comments INTEGER,
    created_utc REAL,
    permalink TEXT,
    url TEXT,
    collected_utc TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_posts_subreddit_created
ON posts(subreddit, created_utc);

CREATE TABLE IF NOT EXISTS comments (
    id TEXT PRIMARY KEY,
    post_id TEXT NOT NULL,
    subreddit TEXT NOT NULL,
    body TEXT,
    score INTEGER,
    created_utc REAL,
    permalink TEXT,
    collected_utc TEXT NOT NULL,
    FOREIGN KEY(post_id) REFERENCES posts(id)
);

CREATE INDEX IF NOT EXISTS idx_comments_post_id
ON comments(post_id);

CREATE INDEX IF NOT EXISTS idx_comments_subreddit_created
ON comments(subreddit, created_utc);
"""


class Database:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.path)
        self.connection.execute("PRAGMA foreign_keys=ON;")
        self.connection.executescript(SCHEMA)

    def close(self) -> None:
        self.connection.close()

    def __enter__(self) -> "Database":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    def upsert_post(self, post: dict) -> None:
        self.connection.execute(
            """
            INSERT INTO posts (
                id, subreddit, title, selftext, score, upvote_ratio,
                num_comments, created_utc, permalink, url, collected_utc
            )
            VALUES (
                :id, :subreddit, :title, :selftext, :score, :upvote_ratio,
                :num_comments, :created_utc, :permalink, :url, :collected_utc
            )
            ON CONFLICT(id) DO UPDATE SET
                subreddit=excluded.subreddit,
                title=excluded.title,
                selftext=excluded.selftext,
                score=excluded.score,
                upvote_ratio=excluded.upvote_ratio,
                num_comments=excluded.num_comments,
                created_utc=excluded.created_utc,
                permalink=excluded.permalink,
                url=excluded.url,
                collected_utc=excluded.collected_utc
            """,
            post,
        )

    def upsert_comment(self, comment: dict) -> None:
        self.connection.execute(
            """
            INSERT INTO comments (
                id, post_id, subreddit, body, score,
                created_utc, permalink, collected_utc
            )
            VALUES (
                :id, :post_id, :subreddit, :body, :score,
                :created_utc, :permalink, :collected_utc
            )
            ON CONFLICT(id) DO UPDATE SET
                post_id=excluded.post_id,
                subreddit=excluded.subreddit,
                body=excluded.body,
                score=excluded.score,
                created_utc=excluded.created_utc,
                permalink=excluded.permalink,
                collected_utc=excluded.collected_utc
            """,
            comment,
        )

    def commit(self) -> None:
        self.connection.commit()
