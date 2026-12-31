import csv
import io
import json
import urllib.request
from datetime import datetime, timezone

URLS = [
    "https://raw.githubusercontent.com/oladeeayo/open-matchday/master/data/ENG_1_premier-league/results_2627.csv",
    "https://www.football-data.co.uk/mmz4281/2627/E0.csv",
]

def pick(row, *keys):
    lower_map = { (k or "").strip().lower(): (v or "").strip() for k, v in row.items() if k is not None }
    for key in keys:
        val = lower_map.get(key.lower(), "")
        if val != "":
            return val
    return ""

matches = []
used_url = None

for url in URLS:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8-sig", errors="replace")

        if "<html" in raw[:200].lower():
            continue

        reader = csv.DictReader(io.StringIO(raw))
        temp = []
        for row in reader:
            home = pick(row, "hometeam", "home", "home_team", "team1")
            away = pick(row, "awayteam", "away", "away_team", "team2")
            if not home or not away:
                continue
            temp.append({
                "date": pick(row, "date", "matchdate"),
                "home": home,
                "away": away,
                "home_corners": pick(row, "hc", "homecorners", "home_corners"),
                "away_corners": pick(row, "ac", "awaycorners", "away_corners"),
                "home_yellow": pick(row, "hy", "homeyellow", "home_yellow"),
                "away_yellow": pick(row, "ay", "awayyellow", "away_yellow"),
                "home_red": pick(row, "hr", "homered", "home_red"),
                "away_red": pick(row, "ar", "awayred", "away_red"),
            })

        if temp:
            matches = temp
            used_url = url
            break
    except Exception:
        continue

output = {
    "updated_at_utc": datetime.now(timezone.utc).isoformat(),
    "source_url": used_url,
    "total_matches": len(matches),
    "recent_matches": matches[-30:],
}

with open("stats.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)
