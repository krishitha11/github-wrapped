"""
stats.py

Turns raw GitHub activity data into the fun, "wrapped"-style stats:
totals, streaks, busiest day, top repo, top language, word cloud data, etc.
"""

import re
from collections import Counter, defaultdict
from datetime import datetime


COMMON_WORDS = {
    "the", "a", "an", "to", "and", "of", "in", "for", "on", "with", "fix",
    "add", "update", "remove", "change", "changes", "initial", "commit",
    "merge", "pull", "request", "from", "into", "branch",
}


def _parse_date(commit: dict) -> datetime:
    date_str = commit["commit"]["author"]["date"]
    return datetime.strptime(date_str, "%Y-%m-%dT%H:%M:%SZ")


def compute_stats(activity: dict, username: str, year: int) -> dict:
    all_commits = []  # (repo_name, commit) pairs
    for repo_name, data in activity.items():
        for commit in data["commits"]:
            all_commits.append((repo_name, commit))

    total_commits = len(all_commits)

    # Commits per repo
    commits_per_repo = Counter(repo for repo, _ in all_commits)
    top_repo = commits_per_repo.most_common(1)[0] if commits_per_repo else (None, 0)

    # Commits per day of week / month / date
    dates = [_parse_date(c) for _, c in all_commits]
    per_weekday = Counter(d.strftime("%A") for d in dates)
    per_month = Counter(d.strftime("%B") for d in dates)
    per_day = Counter(d.strftime("%Y-%m-%d") for d in dates)

    busiest_day = per_day.most_common(1)[0] if per_day else (None, 0)
    busiest_weekday = per_weekday.most_common(1)[0] if per_weekday else (None, 0)
    busiest_month = per_month.most_common(1)[0] if per_month else (None, 0)

    # Longest streak of consecutive days with a commit
    unique_days = sorted(set(d.date() for d in dates))
    longest_streak = _longest_streak(unique_days)

    # Top language across repos with activity
    languages = Counter(
        data["language"] for data in activity.values() if data["language"]
    )
    top_language = languages.most_common(1)[0] if languages else (None, 0)

    # Commit message word frequency (for a word cloud)
    words = Counter()
    for _, commit in all_commits:
        msg = commit["commit"]["message"].lower()
        first_line = msg.splitlines()[0] if msg else ""
        for word in re.findall(r"[a-z']+", first_line):
            if word not in COMMON_WORDS and len(word) > 2:
                words[word] += 1

    top_words = words.most_common(15)

    # Total stars across repos touched this year
    total_stars = sum(data["stargazers_count"] for data in activity.values())

    return {
        "username": username,
        "year": year,
        "total_commits": total_commits,
        "total_repos_touched": len(activity),
        "top_repo": {"name": top_repo[0], "commits": top_repo[1]},
        "busiest_day": {"date": busiest_day[0], "commits": busiest_day[1]},
        "busiest_weekday": {"name": busiest_weekday[0], "commits": busiest_weekday[1]},
        "busiest_month": {"name": busiest_month[0], "commits": busiest_month[1]},
        "longest_streak": longest_streak,
        "top_language": {"name": top_language[0], "repos": top_language[1]},
        "top_words": top_words,
        "total_stars": total_stars,
        "repo_breakdown": dict(commits_per_repo),
    }


def _longest_streak(days: list) -> int:
    """Given a sorted list of unique date objects, find the longest run of consecutive days."""
    if not days:
        return 0
    longest = 1
    current = 1
    for i in range(1, len(days)):
        if (days[i] - days[i - 1]).days == 1:
            current += 1
            longest = max(longest, current)
        else:
            current = 1
    return longest
