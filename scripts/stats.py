"""Draw real GitHub data. No token or a failed request leaves existing images untouched."""
import json, os, sys, datetime as dt, urllib.request
from lib import *

Q = """query($u:String!,$a:String){user(login:$u){
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount weekday}}}}
 repositories(first:100,after:$a,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount pageInfo{hasNextPage endCursor}
  nodes{stargazerCount languages(first:20){edges{size node{name}}}}}}}"""

def fetch(user, token):
    after, stars, langs = None, 0, {}
    while True:
        req = urllib.request.Request("https://api.github.com/graphql",
            json.dumps({"query": Q, "variables": {"u": user, "a": after}}).encode(), {"Authorization": "bearer "+token})
        r = json.load(urllib.request.urlopen(req, timeout=30))
        if r.get("errors"): sys.exit(str(r["errors"]))
        u = r["data"]["user"]; repos = u["repositories"]
        for n in repos["nodes"]:
            stars += n["stargazerCount"]
            for e in n["languages"]["edges"]: langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0)+e["size"]
        if not repos["pageInfo"]["hasNextPage"]:
            return u["contributionsCollection"]["contributionCalendar"], repos["totalCount"], stars, langs
        after = repos["pageInfo"]["endCursor"]

def streaks(days):
    best = run = 0
    for d in days:
        run = run+1 if d["contributionCount"] else 0; best = max(best, run)
    tail = days if days and days[-1]["contributionCount"] else days[:-1]  # today may still be empty
    cur = 0
    for d in reversed(tail):
        if not d["contributionCount"]: break
        cur += 1
    return cur, best

def draw(data):
    s = SVG(330, "Contribution activity" if data else "Contribution data not synced yet")
    header(s, "03", "ACTIVITY", "記録")
    weeks = data[0]["weeks"][-53:] if data else []
    top = max([d["contributionCount"] for w in weeks for d in w["contributionDays"]] or [1]) or 1
    for i in range(53):
        days = weeks[i]["contributionDays"] if i < len(weeks) else ([] if data else [{"weekday": j, "contributionCount": None} for j in range(7)])
        for d in days:
            n = d["contributionCount"]; x, y = 36+i*14.5, 130+d["weekday"]*17
            if not n: s.rect(x, y, 11, 13, "none", f'stroke="{STONE}" stroke-width=".7"')
            else: s.rect(x, y, 11, 13, RED, f'opacity="{[.3,.5,.75,1][min(3, int(4*n/top))]}"')
    s.text(32, 300, f'{data[0]["totalContributions"]} contributions / last 12 months' if data else "Awaiting first sync. No values shown.", 24, "serif")
    s.text(808, 300, "UPDATED "+dt.date.today().isoformat() if data else "NOT SYNCED", 16, "mono", STONE, anchor="end")
    s.save("assets/data/activity.svg")

    s = SVG(470, "GitHub statistics" if data else "GitHub statistics not synced yet")
    header(s, "04", "INDEX", "統計")
    vals = ["—"]*4
    langs = []
    if data:
        cal, count, stars, L = data
        days = [d for w in cal["weeks"] for d in w["contributionDays"]]
        vals = [str(v) for v in (count, stars, *streaks(days))]
        total = sum(L.values())
        langs = [(n, v/total) for n, v in sorted(L.items(), key=lambda x: -x[1])[:5]] if total else []
    for i, (v, label) in enumerate(zip(vals, ["PUBLIC REPOS", "STARS", "STREAK NOW", "BEST / 12 MO"])):
        x = 32+i*196
        s.text(x, 180, v, 64, "black", RED if i == 2 else INK, fit=175)
        s.text(x, 214, label, 17, "mono")
    s.line(32, 240, 808, 240, STONE)
    if not langs:
        s.text(32, 300, "Language mix appears after sync." if not data else "No language data yet.", 26, "serif")
    for i, (n, p) in enumerate(langs):
        y = 276+i*38
        s.text(32, y+8, n, 22, "sans", fit=170)
        s.rect(220, y-6, 480, 14, "none", f'stroke="{STONE}"')
        s.rect(220, y-6, 480*p, 14, RED if i == 0 else INK)
        s.text(808, y+8, f"{p:.0%}" if p >= .005 else "<1%", 20, "mono", anchor="end")
    s.save("assets/data/stats.svg")

if __name__ == "__main__":
    if "--placeholder" in sys.argv: draw(None); sys.exit()
    cfg = json.loads((ROOT/"config/profile.json").read_text())
    user = cfg["github_username"] or os.environ.get("GITHUB_REPOSITORY_OWNER")
    token = os.environ.get("GITHUB_TOKEN")
    if not (user and token): sys.exit("Need GITHUB_TOKEN and a username; images left unchanged.")
    draw(fetch(user, token))
