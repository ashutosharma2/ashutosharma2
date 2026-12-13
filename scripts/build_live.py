"""Draw the weekly activity chart and the yearly totals from live GitHub data.

Needs only Python and a GITHUB_TOKEN. Usage:  python scripts/build_live.py <user> <output folder>
"""
import json
import os
import sys
import urllib.request
from datetime import date, timedelta
from pathlib import Path

from draw import THEMES, Drawing, rounded

QUERY = """query($login: String!) { user(login: $login) {
  contributionsCollection {
    totalCommitContributions totalPullRequestContributions
    contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } } }
  repositories(ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) { totalCount } } }"""


def fetch(login):
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": login})
    with urllib.request.urlopen(request, timeout=30) as reply:
        body = json.load(reply)
    if body.get("errors"):
        sys.exit(f"GitHub returned an error: {body['errors']}")
    return body["data"]["user"]


def month_labels(weeks):
    """(week number, month name) for each week where a new month starts."""
    labels, last = [], None
    for i, week in enumerate(weeks):
        month = date.fromisoformat(week["contributionDays"][0]["date"]).strftime("%b")
        if month != last and (not labels or i - labels[-1][0] > 2):
            labels.append((i, month))
        last = month
    return labels


def longest_streak(days):
    best = run = 0
    for day in days:
        run = run + 1 if day["contributionCount"] else 0
        best = max(best, run)
    return best


def frame(t, title, label, note):
    d = Drawing(420, 204, title)
    rounded(d, t, 420, 204)
    d.add(f'<circle cx="25" cy="29" r="3" fill="{t["green"]}"/>')
    d.text(36, 33, label.upper(), "m", 10.5, t["soft"], letter_spacing="1.3")
    d.text(398, 33, note, "m", 10, t["muted"], text_anchor="end")
    return d


def activity(theme, weeks, recent, folder):
    t = THEMES[theme]
    d = frame(t, f"Contributions per week over the last year. {recent} in the last 30 days.",
              "Activity · 52 weeks", f"updated {date.today():%-d %b %Y}")
    d.text(21, 83, recent, "t", 32, t["ink"])
    beside = 30 + len(str(recent)) * 19
    d.text(beside, 69, "contributions in the", "m", 11, t["soft"])
    d.text(beside, 84, "last 30 days", "m", 11, t["muted"])
    sums = [sum(day["contributionCount"] for day in w["contributionDays"]) for w in weeks]
    peak, step, base, tall = max(sums) or 1, 376 / len(sums), 168, 62
    for i, value in enumerate(sums):
        h = max(2, value / peak * tall)
        strength = f' opacity="{.45 + .55 * value / peak:.2f}"' if value else ""
        d.add(f'<rect x="{22 + i * step:.1f}" y="{base - h:.1f}" width="{step - 2:.1f}" height="{h:.1f}" rx="1" fill="{t["green"] if value else t["edge"]}"{strength}/>')
    for i, month in month_labels(weeks)[::2]:
        if i < len(weeks) - 2:
            d.text(f"{22 + i * step:.1f}", 187, month, "m", 10, t["muted"])
    middle = min(max(22 + (sums.index(peak) + .5) * step, 60), 352)
    d.text(f"{middle:.1f}", base - tall - 7, f"peak {peak}/wk", "m", 10, t["muted"], text_anchor="middle")
    d.save(folder / f"activity-{theme}.svg", trim=False)


def stats(theme, numbers, folder):
    t = THEMES[theme]
    d = frame(t, "Last 12 months: " + ", ".join(f"{v} {label}" for v, label in numbers), "GitHub · last 12 months", "from GitHub")
    d.add(f'<path d="M22 119H398M150 56V184M276 56V184" stroke="{t["edge"]}"/>')
    for i, (value, label) in enumerate(numbers):
        x, y = (22, 164, 290)[i % 3], (84, 153)[i // 3]
        d.text(x, y, value, "t", 28, t["ink"], letter_spacing="-.4")
        d.text(x, y + 18, label, "m", 10.5, t["muted"])
    d.save(folder / f"stats-{theme}.svg", trim=False)


if __name__ == "__main__":
    user, folder = fetch(sys.argv[1]), Path(sys.argv[2])
    year = user["contributionsCollection"]
    weeks = year["contributionCalendar"]["weeks"]
    days = [day for w in weeks for day in w["contributionDays"]]
    cutoff = (date.fromisoformat(days[-1]["date"]) - timedelta(days=29)).isoformat()
    recent = sum(day["contributionCount"] for day in days if day["date"] >= cutoff)
    numbers = [(year["contributionCalendar"]["totalContributions"], "contributions"),
               (year["totalCommitContributions"], "commits"),
               (sum(1 for day in days if day["contributionCount"]), "active days"),
               (longest_streak(days), "day best streak"),
               (year["totalPullRequestContributions"], "pull requests"),
               (user["repositories"]["totalCount"], "public repos")]
    for theme in THEMES:
        activity(theme, weeks, recent, folder)
        stats(theme, numbers, folder)
    print(numbers, "| last 30 days:", recent)
