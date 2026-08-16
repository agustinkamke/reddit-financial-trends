from __future__ import annotations

import argparse
import sys

import prawcore

from .collector import VALID_SORTS, VALID_TIME_FILTERS, collect
from .config import ConfigurationError, load_settings
from .database import Database
from .reddit_client import build_reddit_client, test_connection


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="reddit-financial-trends",
        description="Read-only Reddit Data API collector.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser(
        "test",
        help="Test Reddit credentials and API connectivity.",
    )

    collect_parser = subparsers.add_parser(
        "collect",
        help="Collect public posts and comments into SQLite.",
    )
    collect_parser.add_argument(
        "--subreddits",
        nargs="+",
        help="Subreddits without r/. Defaults to REDDIT_SUBREDDITS from .env.",
    )
    collect_parser.add_argument(
        "--sort",
        choices=sorted(VALID_SORTS),
        default="new",
        help="Reddit listing to collect.",
    )
    collect_parser.add_argument(
        "--time-filter",
        choices=sorted(VALID_TIME_FILTERS),
        default="day",
        help="Used only with --sort top.",
    )
    collect_parser.add_argument(
        "--limit",
        type=int,
        help="Posts per subreddit. Defaults to REDDIT_POST_LIMIT.",
    )
    collect_parser.add_argument(
        "--comment-limit",
        type=int,
        help="Comments per post. Set 0 to skip comments.",
    )

    return parser


def cmd_test() -> int:
    settings = load_settings(require_credentials=True)
    reddit = build_reddit_client(settings)
    test_connection(reddit)

    print("Reddit API connection OK.")
    print("Client configured as read-only.")
    return 0


def cmd_collect(args: argparse.Namespace) -> int:
    settings = load_settings(require_credentials=True)
    reddit = build_reddit_client(settings)

    subreddits = (
        tuple(name.removeprefix("r/") for name in args.subreddits)
        if args.subreddits
        else settings.subreddits
    )

    post_limit = args.limit if args.limit is not None else settings.post_limit
    comment_limit = (
        args.comment_limit
        if args.comment_limit is not None
        else settings.comment_limit
    )

    if post_limit < 0 or comment_limit < 0:
        raise ConfigurationError("Limits must be >= 0.")

    with Database(settings.database_path) as database:
        result = collect(
            reddit,
            database,
            subreddits,
            sort=args.sort,
            post_limit=post_limit,
            comment_limit=comment_limit,
            time_filter=args.time_filter,
        )

    print(f"Collected posts:    {result['posts']}")
    print(f"Collected comments: {result['comments']}")
    print(f"SQLite database:    {result['database']}")
    return 0


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        if args.command == "test":
            return cmd_test()

        if args.command == "collect":
            return cmd_collect(args)

        parser.error("Unknown command.")
        return 2

    except ConfigurationError as exc:
        print(f"CONFIGURATION ERROR: {exc}", file=sys.stderr)
        return 2

    except prawcore.exceptions.ResponseException as exc:
        print(
            "REDDIT AUTHENTICATION ERROR: Reddit rejected the OAuth request. "
            "Check CLIENT_ID / CLIENT_SECRET and confirm the app has API access.",
            file=sys.stderr,
        )
        print(str(exc), file=sys.stderr)
        return 3

    except prawcore.exceptions.Forbidden as exc:
        print(
            "REDDIT ACCESS ERROR (403): credentials were accepted, "
            "but this request is not permitted for the app/account.",
            file=sys.stderr,
        )
        print(str(exc), file=sys.stderr)
        return 4

    except prawcore.exceptions.TooManyRequests as exc:
        print(
            "REDDIT RATE LIMIT: Reddit asked the application to slow down.",
            file=sys.stderr,
        )
        print(str(exc), file=sys.stderr)
        return 5

    except Exception as exc:
        print(f"ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
