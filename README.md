# Reddit Financial Trends

Personal, read-only Python project prepared to consume the Reddit Data API once API access is approved.

The project:

- authenticates with Reddit using OAuth through PRAW;
- reads public posts and comments;
- can monitor `r/wallstreetbets`, `r/stocks`, `r/investing`, or any configured subreddit;
- stores data locally in SQLite;
- does **not** post, vote, send messages, or perform moderation actions;
- keeps API credentials in a local `.env` file that is excluded from Git.

## 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/reddit-financial-trends.git
cd reddit-financial-trends
```

## 2. Create a virtual environment

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 3. Wait for Reddit API approval

Until Reddit gives you API credentials, the repository is already ready.

Once approved, create your local `.env` from `.env.example`.

### Windows PowerShell

```powershell
Copy-Item .env.example .env
```

### Linux / macOS

```bash
cp .env.example .env
```

Then fill only these values:

```env
REDDIT_CLIENT_ID=YOUR_CLIENT_ID
REDDIT_CLIENT_SECRET=YOUR_CLIENT_SECRET
REDDIT_USER_AGENT=python:reddit-financial-trends:v1.0 (by u/YOUR_REDDIT_USERNAME)
```

Do **not** upload `.env` to GitHub.

## 4. Test the connection

```bash
python -m src.main test
```

## 5. Collect posts

Newest posts:

```bash
python -m src.main collect --sort new --limit 25
```

Hot posts:

```bash
python -m src.main collect --sort hot --limit 25
```

Top posts from the day:

```bash
python -m src.main collect --sort top --time-filter day --limit 25
```

Only one subreddit:

```bash
python -m src.main collect --subreddits wallstreetbets --sort new --limit 50
```

Multiple subreddits:

```bash
python -m src.main collect --subreddits wallstreetbets stocks investing --sort new --limit 25
```

## 6. Stored data

SQLite database:

```text
data/reddit_data.sqlite3
```

Tables:

- `posts`
- `comments`

## 7. Configuration

All normal configuration lives in `.env`.

Example:

```env
REDDIT_SUBREDDITS=wallstreetbets,stocks,investing
REDDIT_POST_LIMIT=25
REDDIT_COMMENT_LIMIT=50
DATABASE_PATH=data/reddit_data.sqlite3
```

## Security

Never commit:

- `.env`
- client secrets
- access tokens
- API keys

The included `.gitignore` already protects `.env`.

Before the first push, verify:

```bash
git status
```

`.env` must **not** appear in the files to commit.

## Scope

This repository is intentionally read-only. It is designed for aggregate trend analysis of public Reddit discussions. It does not automate interactions with Reddit users.
