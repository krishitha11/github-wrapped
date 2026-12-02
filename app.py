"""Web application for generating shareable GitHub Wrapped reports."""

import os
import re
from datetime import datetime

from flask import Flask, render_template, request

from github_client import GitHubClient
from stats import compute_stats

app = Flask(__name__)
CURRENT_YEAR = datetime.now().year
USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$")


@app.get("/")
def home():
    return render_template("home.html", current_year=CURRENT_YEAR, error=None)


@app.get("/wrapped")
def wrapped():
    username = request.args.get("username", "").strip()
    year_text = request.args.get("year", str(CURRENT_YEAR))

    if not USERNAME_PATTERN.fullmatch(username):
        return render_template(
            "home.html", current_year=CURRENT_YEAR,
            error="Enter a valid GitHub username (letters, numbers, and hyphens).",
            username=username, year=year_text,
        ), 400

    try:
        year = int(year_text)
    except (TypeError, ValueError):
        year = 0
    if year < 2008 or year > CURRENT_YEAR:
        return render_template(
            "home.html", current_year=CURRENT_YEAR,
            error=f"Choose a year from 2008 to {CURRENT_YEAR}.",
            username=username, year=year_text,
        ), 400

    try:
        activity = GitHubClient(username, token=os.getenv("GITHUB_TOKEN")).get_year_activity(year)
    except Exception as exc:
        # Keep the detailed exception out of the public response.
        app.logger.warning("GitHub lookup failed for %s (%s): %s", username, year, exc)
        return render_template(
            "home.html", current_year=CURRENT_YEAR,
            error="GitHub couldn't provide that report right now. Check the username and try again shortly.",
            username=username, year=year,
        ), 502

    if not activity:
        return render_template(
            "home.html", current_year=CURRENT_YEAR,
            error=f"No public commits found for @{username} in {year}. Try another year or username.",
            username=username, year=year,
        ), 404

    stats = compute_stats(activity, username, year)
    return render_template("report.html", stats=stats, home_url="/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
