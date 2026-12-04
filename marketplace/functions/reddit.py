"""Fetch a small, safe representation of a public Reddit feed."""

import re
from urllib.parse import urljoin

import requests


class RedditFeedError(Exception):
    """Raised when Reddit cannot provide a usable feed."""


def get_reddit_posts(subreddit="django", limit=8):
    """Return title, author, and original Reddit URL for recent posts."""

    if not re.fullmatch(r"[A-Za-z0-9_]{2,21}", subreddit):
        raise ValueError("Invalid subreddit name.")
    if not 1 <= limit <= 25:
        raise ValueError("The post limit must be between 1 and 25.")

    url = f"https://www.reddit.com/r/{subreddit}/.json"
    headers = {
        "User-Agent": "MakersMarket/2.0 (Django educational project)",
    }
    try:
        response = requests.get(
            url,
            headers=headers,
            params={"limit": limit, "raw_json": 1},
            timeout=(3.05, 8),
        )
        response.raise_for_status()
        payload = response.json()
    except (requests.RequestException, ValueError) as exc:
        raise RedditFeedError("The Reddit feed could not be retrieved.") from exc

    try:
        children = payload["data"]["children"]
    except (KeyError, TypeError) as exc:
        raise RedditFeedError("Reddit returned an unexpected response.") from exc
    if not isinstance(children, list):
        raise RedditFeedError("Reddit returned an unexpected response.")

    posts = []
    for item in children[:limit]:
        post = item.get("data", {}) if isinstance(item, dict) else {}
        title = post.get("title")
        if not title:
            continue
        permalink = post.get("permalink") or post.get("url") or ""
        posts.append(
            {
                "title": title,
                "author": post.get("author") or "[deleted]",
                "url": urljoin("https://www.reddit.com", permalink),
            }
        )
    return posts
