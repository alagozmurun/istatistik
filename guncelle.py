import csv
import json
import urllib.request
from datetime import datetime, timezone

CSV_URL = "https://raw.githubusercontent.com/oladeeayo/open-matchday/master/data/ENG_1_premier-league/results_2627.csv"

with urllib.request.urlopen(CSV_URL, timeout=30) as resp:
    lines = [line.decode("utf-8", errors="replace") for line in resp.readlines()]

reader = csv.DictReader(lines)
matches = []

for row in reader:
    home = (row.get("HomeTeam") or "").strip()
    away = (row.get("AwayTeam") or "").strip()
    if not home or not away:
        continue
    matches.append({
        "date": (row.get("Date") or "").strip(),
        "home": home,
        "away": away,
        "home_corners": (row.get("HC") or "").strip(),
        "away_corners": (row.get("AC") or "").strip(),
        "home_yellow": (row.get("HY") or "").strip(),
        "away_yellow": (row.get("AY") or "").strip(),
        "home_red": (row.get("HR") or "").strip(),
        "away_red": (row.get("AR") or "").strip(),
    })

output = {
    "updated_at_utc": datetime.now(timezone.utc).isoformat(),
    "total_matches": len(matches),
    "recent_matches": matches[-30:],
}

with open("stats.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)
