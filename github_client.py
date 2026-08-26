"""
github_client.py

Handles all communication with the GitHub REST API.
Fetches a user's public repos and commit activity for a given year.
"""

import os
import time
import requests
from datetime import datetime
from typing import Optional, List, Dict

GITHUB_API = "https://api.github.com"


class GitHubClient:
    def __init__(self, username: str, token: Optional[str] = None):
        self.username = username
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/vnd.github+json"})

        # A token isn't required for public data, but raises your rate limit
        # from 60 requests/hour to 5000 requests/hour. Highly recommended.
        if token:
            self.session.headers.update({"Authorization": f"Bearer {token}"})

    def _get(self, url: str, params: Optional[dict] = None):
        resp = self.session.get(url, params=params)
        if resp.status_code == 403 and "rate limit" in resp.text.lower():
            reset = int(resp.headers.get("X-RateLimit-Reset", time.time() + 60))
            wait = max(reset - time.time(), 1)
            print(f"Rate limited. Waiting {wait:.0f}s...")
            time.sleep(wait)
            return self._get(url, params)
        resp.raise_for_status()
        return resp.json()

    def get_repos(self) -> List[dict]:
        """Fetch all public repos owned by the user."""
        repos = []
        page = 1
        while True:
            batch = self._get(
                f"{GITHUB_API}/users/{self.username}/repos",
                params={"per_page": 100, "page": page, "type": "owner"},
            )
            if not batch:
                break
            repos.extend(batch)
            page += 1
        return repos

    def get_commits_for_repo(self, repo_name: str, year: int) -> List[dict]:
        """Fetch commits authored by the user in a given repo for a given year."""
        since = f"{year}-01-01T00:00:00Z"
        until = f"{year}-12-31T23:59:59Z"
        commits = []
        page = 1
        while True:
            try:
                batch = self._get(
                    f"{GITHUB_API}/repos/{self.username}/{repo_name}/commits",
                    params={
                        "author": self.username,
                        "since": since,
                        "until": until,
                        "per_page": 100,
                        "page": page,
                    },
                )
            except requests.HTTPError as e:
                # Empty repos (409) or no access - just skip
                if e.response.status_code in (409, 404, 500):
                    break
                raise
            if not batch:
                break
            commits.extend(batch)
            page += 1
        return commits

    def get_year_activity(self, year: int) -> dict:
        """
        Pull together all repos + commits for the given year.
        Returns a dict: {repo_name: [commit, commit, ...]}
        """
        repos = self.get_repos()
        activity = {}
        for repo in repos:
            name = repo["name"]
            commits = self.get_commits_for_repo(name, year)
            if commits:
                activity[name] = {
                    "commits": commits,
                    "language": repo.get("language"),
                    "stargazers_count": repo.get("stargazers_count", 0),
                }
        return activity
