import csv
import io
import json
import os
import urllib.request
from datetime import datetime, timezone

URLS = [
    "https://raw.githubusercontent.com/oladeeayo/open-matchday/master/data/ENG_1_premier-league/results_2627.csv",
    "https://www.football-data.co.uk/mmz4281/2627/E0.csv",
]

def pick(row, *keys):
    lower_map = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items() if k is not None}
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
        for idx, row in enumerate(reader, start=1):
            home = pick(row, "hometeam", "home", "home_team", "team1")
            away = pick(row, "awayteam", "away", "away_team", "team2")
            if not home or not away:
                continue
            hc = pick(row, "hc", "homecorners", "home_corners")
            ac = pick(row, "ac", "awaycorners", "away_corners")
            hy = pick(row, "hy", "homeyellow", "home_yellow")
            ay = pick(row, "ay", "awayyellow", "away_yellow")
            hr = pick(row, "hr", "homered", "home_red")
            ar = pick(row, "ar", "awayred", "away_red")
            # Henüz oynanmamış satırları dışarıda bırak (en azından skor veya korner/kart olmalı)
            fthg = pick(row, "fthg", "hg", "home_goals")
            ftag = pick(row, "ftag", "ag", "away_goals")
            if not any([fthg, ftag, hc, ac, hy, ay]):
                continue
            temp.append({
                "id": idx,
                "date": pick(row, "date", "matchdate"),
                "home": home,
                "away": away,
                "score": f"{fthg}-{ftag}" if (fthg != "" or ftag != "") else "-",
                "home_corners": hc,
                "away_corners": ac,
                "home_yellow": hy,
                "away_yellow": ay,
                "home_red": hr,
                "away_red": ar,
            })
        if temp:
            matches = temp
            used_url = url
            break
    except Exception:
        continue

upcoming = []
api_key = os.environ.get("FD_API_KEY", "").strip()
if api_key:
    try:
        req = urllib.request.Request(
            "https://api.football-data.org/v4/competitions/PL/matches?status=SCHEDULED",
            headers={"X-Auth-Token": api_key},
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        for m in data.get("matches", []):
            upcoming.append({
                "matchday": m.get("matchday"),
                "utcDate": m.get("utcDate"),
                "home": (m.get("homeTeam") or {}).get("name", ""),
                "away": (m.get("awayTeam") or {}).get("name", ""),
            })
    except Exception:
        pass

output = {
    "updated_at_utc": datetime.now(timezone.utc).isoformat(),
    "season": "2026-2027",
    "source_url": used_url,
    "played_matches_count": len(matches),
    "total_matches": len(matches),
    "matches": matches,
    "upcoming_fixtures": upcoming,
}

with open("stats.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)
