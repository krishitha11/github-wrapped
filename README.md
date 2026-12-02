# 🎁 GitHub Wrapped

Your own "Spotify Wrapped," but for your GitHub commit history. Point it at
any public GitHub username and a year, and it generates a shareable,
dark-themed HTML report with stats like:

- Total commits and repos touched
- Longest commit streak
- Busiest day, weekday, and month
- Top language and top repo
- Most common words in your commit messages

## Demo

![screenshot placeholder](docs/screenshot.png)
*(Run the tool and drop a screenshot here!)*

## Setup

```bash
git clone https://github.com/YOUR_USERNAME/github-wrapped.git
cd github-wrapped
pip install -r requirements.txt
```

Optional but recommended — create a `.env` file (see `.env.example`) with a
[GitHub personal access token](https://github.com/settings/tokens) to raise
your API rate limit from 60 requests/hour to 5,000/hour:

```
GITHUB_TOKEN=ghp_yourtokenhere
```

## Usage

```bash
python main.py --username YOUR_USERNAME --year 2026
```

Then open `output/wrapped.html` in your browser.

## Run as a website

```bash
pip install -r requirements.txt
flask --app app run
```

Open `http://127.0.0.1:5000`, enter a public GitHub username and year, then
share the generated `/wrapped?username=...&year=...` link.

### Deploy on Render

This repository includes a `render.yaml` Blueprint for a free Render web
service. In Render, choose **New → Blueprint**, connect this repository, and
deploy the `github-wrapped` service. Add `GITHUB_TOKEN` as an environment
secret in the service settings to increase GitHub API rate limits. A token is
optional for a quick demo, but public traffic can use up GitHub's unauthenticated
API allowance. Free Render services can spin down after inactivity.

Optional flags:

```bash
python main.py --username torvalds --year 2026 --output output/torvalds.html --json-out output/torvalds.json
```

## How it works

1. `github_client.py` — talks to the GitHub REST API, pulls your repos and
   the commits you authored within the target year.
2. `stats.py` — crunches the raw commit data into fun, human-readable stats.
3. `render.py` + `templates/report.html` — renders everything into a single
   shareable HTML page using Jinja2.

## Ideas for extending this project

- Add a second data source (Spotify listening history, journal entries) and
  merge into one combined "wrapped."
- Export the report as a shareable image (using Pillow) instead of just HTML.
- Add a commit-heatmap calendar view (like GitHub's own contribution graph).
- Deploy it as a small web app where anyone can generate their own wrapped
  by typing in a username.

## License

MIT — do whatever you want with this.
