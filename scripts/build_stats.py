"""Generate GitHub statistic cards for the profile README.

Writes assets/stats/{overview,languages,streak}.svg using the GitHub GraphQL
API and the same palette as the project cards (scripts/build_assets.py).

Usage:  GITHUB_TOKEN=... python scripts/build_stats.py [output_dir]
"""
import datetime as dt
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

USER = os.environ.get("STATS_USER", "AdyaaKhera")
OUT = os.path.join(sys.argv[1] if len(sys.argv) > 1 else "assets", "stats")
EXCLUDED_LANGS = {"Jupyter Notebook"}  # byte counts are dominated by embedded cell outputs

# Palette (matches scripts/build_assets.py)
BG0 = "#000000"
BG1 = "#0b0e17"
BG2 = "#111626"
PANEL = "#0a0c14"
LINE = "#1e2638"
ACCENT = "#7B97E8"
ROYAL = "#1F3FA6"
TEXT = "#F3F5FA"
MUTED = "#8A93A8"
LANG_COLORS = ["#7B97E8", "#C9D6FF", "#3F68E0", "#8F9AB5", "#1F3FA6", "#4B5468"]  # one blue family, alternating light/dark
HEAT = ["#161B2B", "#1F3FA6", "#3F68E0", "#7B97E8", "#C9D6FF"]  # evenly spaced in lightness

SANS = "'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"


def token():
    t = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if t:
        return t
    return subprocess.check_output(["gh", "auth", "token"], text=True).strip()


def gql(query, **variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token()}", "User-Agent": "profile-stats"},
    )
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                body = json.load(r)
            break
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as e:
            transient = not isinstance(e, urllib.error.HTTPError) or e.code in (429, 500, 502, 503, 504)
            if not transient or attempt == 4:
                raise
            wait = 2 ** attempt * 5
            print(f"GraphQL request failed ({e}); retrying in {wait}s", file=sys.stderr)
            time.sleep(wait)
    if body.get("errors"):
        raise RuntimeError(body["errors"])
    return body["data"]


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ---------------------------------------------------------------- data

def fetch():
    base = gql("""query($u:String!){user(login:$u){createdAt
      pullRequests{totalCount}
      repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,first:100){totalCount
        nodes{stargazerCount languages(first:20,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}""",
               u=USER)["user"]

    created = dt.datetime.fromisoformat(base["createdAt"].replace("Z", "+00:00"))
    now = dt.datetime.now(dt.timezone.utc)
    days, totals = {}, {"commits": 0, "prs": 0, "reviews": 0, "issues": 0, "private": 0}
    start = created
    while start < now:
        end = min(start + dt.timedelta(days=365), now)
        c = gql("""query($u:String!,$f:DateTime!,$t:DateTime!){user(login:$u){
          contributionsCollection(from:$f,to:$t){totalCommitContributions totalPullRequestContributions
            totalPullRequestReviewContributions totalIssueContributions restrictedContributionsCount
            contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}""",
                u=USER, f=start.isoformat(), t=end.isoformat())["user"]["contributionsCollection"]
        totals["commits"] += c["totalCommitContributions"]
        totals["prs"] += c["totalPullRequestContributions"]
        totals["reviews"] += c["totalPullRequestReviewContributions"]
        totals["issues"] += c["totalIssueContributions"]
        totals["private"] += c["restrictedContributionsCount"]
        for w in c["contributionCalendar"]["weeks"]:
            for d in w["contributionDays"]:
                days[d["date"]] = max(days.get(d["date"], 0), d["contributionCount"])
        start = end

    langs = {}
    for n in base["repositories"]["nodes"]:
        for e in n["languages"]["edges"]:
            name = e["node"]["name"]
            if name not in EXCLUDED_LANGS:
                langs[name] = langs.get(name, 0) + e["size"]

    return {
        "repos": base["repositories"]["totalCount"],
        "stars": sum(n["stargazerCount"] for n in base["repositories"]["nodes"]),
        "since": created.year,
        "totals": totals,
        "days": dict(sorted(days.items())),
        "langs": sorted(langs.items(), key=lambda kv: -kv[1]),
    }


def streaks(days):
    dates = [dt.date.fromisoformat(d) for d in days]
    today = dates[-1]
    longest = (0, None, None)
    run, run_start = 0, None
    for d in dates:
        if days[d.isoformat()] > 0:
            run_start = d if run == 0 else run_start
            run += 1
            if run > longest[0]:
                longest = (run, run_start, d)
        else:
            run = 0
    # current streak: today may still be empty without breaking the streak
    cur, i = 0, len(dates) - 1
    if days[dates[i].isoformat()] == 0:
        i -= 1
    end = dates[i] if i >= 0 else today
    while i >= 0 and days[dates[i].isoformat()] > 0:
        cur += 1
        i -= 1
    cur_start = dates[i + 1] if cur else None
    return (cur, cur_start, end if cur else None), longest


# ---------------------------------------------------------------- svg

def frame(w, h, title, label, body, desc):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">
<title id="t">{esc(title)}</title>
<desc id="d">{esc(desc)}</desc>
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG0}"/><stop offset="1" stop-color="{BG2}"/></linearGradient>
<style>.sans{{font-family:{SANS};}} .mono{{font-family:{MONO};}}</style>
</defs>
<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="url(#bg)" stroke="{LINE}"/>
<text x="28" y="38" class="mono" fill="{ACCENT}" font-size="12" letter-spacing="2.5">{esc(label)}</text>
<text x="27" y="66" class="sans" fill="{TEXT}" font-size="22" font-weight="700">{esc(title)}</text>
{body}
</svg>
'''


def fmt(n):
    return f"{n:,}"


def overview(d):
    t = d["totals"]
    total = sum(d["days"].values())
    rows = [
        ("Contributions", total),
        ("Commits", t["commits"]),
        ("Private contributions", t["private"]),
        ("Pull requests", t["prs"]),
        ("Public repositories", d["repos"]),
        ("Stars earned", d["stars"]),
    ]
    body = []
    for i, (lab, val) in enumerate(rows):
        col, row = i % 2, i // 2
        x, y = 28 + col * 286, 100 + row * 62
        body.append(
            f'<g>'
            f'<rect x="{x}" y="{y}" width="270" height="50" rx="8" fill="{PANEL}" stroke="{LINE}"/>'
            f'<rect x="{x}" y="{y + 12}" width="3" height="26" rx="1.5" fill="{ACCENT}"/>'
            f'<text x="{x + 18}" y="{y + 31}" class="sans" fill="{MUTED}" font-size="14">{esc(lab)}</text>'
            f'<text x="{x + 254}" y="{y + 33}" class="mono" fill="{TEXT}" font-size="20" font-weight="700" text-anchor="end">{fmt(val)}</text></g>')
    body.append(f'<text x="28" y="300" class="mono" fill="{MUTED}" font-size="10" letter-spacing="1">ALL TIME, SINCE {d["since"]}</text>')
    return frame(600, 320, "GitHub Activity", "STATS", "".join(body),
                 f"Contributions {total}, commits {t['commits']}, pull requests {t['prs']}, "
                 f"public repositories {d['repos']}, stars {d['stars']}.")


def languages(d):
    import math
    top = d["langs"][:6]
    total = sum(v for _, v in top) or 1
    cx, cy, r, sw = 160, 176, 74, 28
    circ = 2 * math.pi * r
    body, acc = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{BG2}" stroke-width="{sw}"/>'], 0.0
    for i, (name, v) in enumerate(top):
        frac = v / total
        seg = max(circ * frac - 2, 0.8)  # 2 px gap between slices, tiny slices stay visible
        body.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{LANG_COLORS[i]}" stroke-width="{sw}" '
                    f'stroke-dasharray="{seg:.2f} {circ:.2f}" stroke-dashoffset="{-acc:.2f}" '
                    f'transform="rotate(-90 {cx} {cy})"><title>{esc(name)} {100 * frac:.1f}%</title></circle>')
        acc += circ * frac
    lead, lead_pct = top[0][0], 100 * top[0][1] / total
    body.append(f'<text x="{cx}" y="{cy - 2}" class="mono" fill="{TEXT}" font-size="26" font-weight="700" text-anchor="middle">{lead_pct:.0f}%</text>'
                f'<text x="{cx}" y="{cy + 20}" class="sans" fill="{MUTED}" font-size="13" text-anchor="middle">{esc(lead)}</text>')
    for i, (name, v) in enumerate(top):
        y = 112 + i * 32
        pct = 100 * v / total
        body.append(f'<rect x="300" y="{y - 11}" width="14" height="14" rx="3" fill="{LANG_COLORS[i]}"/>'
                    f'<text x="326" y="{y + 1}" class="sans" fill="{TEXT}" font-size="15">{esc(name)}</text>'
                    f'<text x="572" y="{y + 1}" class="mono" fill="{MUTED}" font-size="14" text-anchor="end">{pct:.1f}%</text>'
                    f'<line x1="300" y1="{y + 12}" x2="572" y2="{y + 12}" stroke="{LINE}"/>')
    note = "BY BYTES, PUBLIC REPOSITORIES"
    if EXCLUDED_LANGS:
        note += ", EXCLUDING " + ", ".join(sorted(EXCLUDED_LANGS)).upper()
    body.append(f'<text x="28" y="300" class="mono" fill="{MUTED}" font-size="10" letter-spacing="1">{esc(note)}</text>')
    return frame(600, 320, "Top Languages", "LANGUAGES", "".join(body),
                 "Languages: " + ", ".join(f"{n} {100 * v / total:.1f}%" for n, v in top) + ".")


def streak(d):
    (cur, cs, ce), (lng, ls, le) = streaks(d["days"])
    rng = lambda a, b: f"{a:%b %d, %Y} - {b:%b %d, %Y}" if a else "No active streak"
    days = list(d["days"].items())[-371:]
    year_total = sum(v for _, v in days[-365:])
    first = dt.date.fromisoformat(days[0][0])
    pad = (first.weekday() + 1) % 7  # weeks start on Sunday
    nz = sorted(v for _, v in days if v > 0) or [1]
    cuts = [nz[int(len(nz) * q)] for q in (0.25, 0.5, 0.75)]  # quartiles of active days, as on GitHub

    cells, cell, gap, x0, y0 = [], 15, 4, 28, 196
    months_seen = set()
    for i, (ds, v) in enumerate(days):
        k = i + pad
        wk, wd = k // 7, k % 7
        if wk >= 53:
            continue
        lvl = 0 if v == 0 else 1 + sum(v > c for c in cuts)
        x, y = x0 + wk * (cell + gap), y0 + wd * (cell + gap)
        cells.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{HEAT[lvl]}"><title>{ds}: {v}</title></rect>')
        date = dt.date.fromisoformat(ds)
        if date.day <= 7 and wd == 0 and (date.year, date.month) not in months_seen:
            months_seen.add((date.year, date.month))
            cells.append(f'<text x="{x}" y="{y0 - 10}" class="mono" fill="{MUTED}" font-size="10">{date:%b}</text>')

    def stat(x, val, lab, sub, delay):
        return (f'<g>'
                f'<text x="{x}" y="112" class="mono" fill="{TEXT}" font-size="30" font-weight="700">{fmt(val)}</text>'
                f'<text x="{x}" y="132" class="sans" fill="{ACCENT}" font-size="13">{esc(lab)}</text>'
                f'<text x="{x}" y="148" class="mono" fill="{MUTED}" font-size="10">{esc(sub)}</text></g>')

    legend_x = 866
    legend = "".join(f'<rect x="{legend_x + 40 + i * 19}" y="340" width="13" height="13" rx="3" fill="{c}"/>' for i, c in enumerate(HEAT))
    body = (stat(28, year_total, "Contributions, last 12 months", "", 0)
            + stat(360, cur, "Current streak (days)", rng(cs, ce), 0.15)
            + stat(692, lng, "Longest streak (days)", rng(ls, le), 0.3)
            + "".join(cells)
            + f'<text x="{legend_x}" y="351" class="mono" fill="{MUTED}" font-size="10">Less</text>{legend}'
            + f'<text x="{legend_x + 140}" y="351" class="mono" fill="{MUTED}" font-size="10">More</text>')
    return frame(1064, 372, "Contribution Streak", "STREAK", body,
                 f"{year_total} contributions in the last 12 months. Current streak {cur} days, longest streak {lng} days.")


def main():
    d = fetch()
    os.makedirs(OUT, exist_ok=True)
    for name, svg in (("overview", overview(d)), ("languages", languages(d)), ("streak", streak(d))):
        with open(os.path.join(OUT, f"{name}.svg"), "w") as f:
            f.write(svg)
        print("wrote", os.path.join(OUT, f"{name}.svg"))


if __name__ == "__main__":
    main()
