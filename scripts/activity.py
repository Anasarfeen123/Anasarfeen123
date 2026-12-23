"""Draws the last year of GitHub contributions as ASCII, for dark and light pages.

Run by .github/workflows/activity.yml. Needs the gh command line tool, signed in.
    python scripts/activity.py USER OUTPUT_FOLDER
"""
import datetime as dt
import json
import subprocess
import sys

QUERY = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date weekday contributionCount}}}}}}"""
CHARS = "·:+#@"
THEMES = {
    "dark": dict(ink="#f0f6fc", soft="#9198a1", levels=["#3d444d", "#8a5a1c", "#c07d2a", "#ffb454", "#ffd9a3"]),
    "light": dict(ink="#1f2328", soft="#59636e", levels=["#c4cad1", "#d99a5b", "#c26a1c", "#a84b00", "#6b2f00"]),
}
X0, Y0, DX, DY = 48, 74, 21.4, 21

user, out = sys.argv[1], sys.argv[2]
raw = subprocess.run(["gh", "api", "graphql", "-f", f"query={QUERY}", "-f", f"u={user}"],
                     check=True, capture_output=True, text=True).stdout
cal = json.loads(raw)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks, total = cal["weeks"], cal["totalContributions"]
# Split the active days into four equal groups, so one very busy week doesn't flatten the rest.
active = sorted(d["contributionCount"] for w in weeks for d in w["contributionDays"] if d["contributionCount"])
cuts = [active[len(active) * i // 4] for i in (1, 2, 3)] if active else []

for theme, t in THEMES.items():
    cells, months, last = [], [], None
    for w, week in enumerate(weeks):
        first = dt.date.fromisoformat(week["contributionDays"][0]["date"])
        if first.month != last and first.day <= 7 and w < len(weeks) - 1:
            months.append(f'<text x="{X0 + w * DX:.1f}" y="48" class="s">{first:%b}</text>')
        last = first.month
        for d in week["contributionDays"]:
            count = d["contributionCount"]
            n = 1 + sum(count > c for c in cuts) if count else 0
            cells.append(f'<text class="l{n}" x="{X0 + w * DX:.1f}" y="{Y0 + d["weekday"] * DY}">{CHARS[n]}</text>')
    days = "".join(f'<text x="0" y="{Y0 + i * DY}" class="s">{n}</text>' for i, n in ((1, "Mon"), (3, "Wed"), (5, "Fri")))
    colours = "".join(f".l{i}{{fill:{c}}}" for i, c in enumerate(t["levels"]))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 212" role="img" aria-label="{total:,} contributions in the last year">
<style>text{{font:700 19px ui-monospace,SFMono-Regular,Menlo,Consolas,"DejaVu Sans Mono",monospace}}.s{{font-size:15px;font-weight:400;fill:{t["soft"]}}}.t{{font-size:17px;fill:{t["ink"]}}}{colours}</style>
<text x="0" y="16" class="t">{total:,} contributions in the last year</text>
{"".join(months)}{days}{"".join(cells)}
</svg>
'''
    open(f"{out}/activity-{theme}.svg", "w").write(svg)
