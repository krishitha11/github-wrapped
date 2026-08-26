"""
main.py

Entry point: fetch GitHub activity for a user + year, compute stats,
and render a shareable "wrapped" style HTML report.

Usage:
    python main.py --username YOUR_USERNAME --year 2026

Optional: set a GITHUB_TOKEN environment variable (or in a .env file)
to raise your API rate limit from 60/hr to 5000/hr. Create one at:
https://github.com/settings/tokens (no special scopes needed for public data)
"""

import argparse
import json
import os
from dotenv import load_dotenv

from github_client import GitHubClient
from stats import compute_stats
from render import render_html

load_dotenv()


def main():
    parser = argparse.ArgumentParser(description="Generate your GitHub Wrapped report")
    parser.add_argument("--username", required=True, help="GitHub username")
    parser.add_argument("--year", type=int, required=True, help="Year to summarize, e.g. 2026")
    parser.add_argument("--output", default="output/wrapped.html", help="Output HTML file path")
    parser.add_argument("--json-out", default=None, help="Optional: also dump raw stats as JSON")
    args = parser.parse_args()

    token = os.getenv("GITHUB_TOKEN")

    print(f"Fetching activity for @{args.username} in {args.year}...")
    client = GitHubClient(args.username, token=token)
    activity = client.get_year_activity(args.year)

    if not activity:
        print("No commits found for that year. Double check the username and year.")
        return

    print("Computing stats...")
    stats = compute_stats(activity, args.username, args.year)

    print("Rendering report...")
    path = render_html(stats, args.output)
    print(f"Done! Open {path} in your browser.")

    if args.json_out:
        with open(args.json_out, "w") as f:
            json.dump(stats, f, indent=2, default=str)
        print(f"Raw stats also saved to {args.json_out}")


if __name__ == "__main__":
    main()
