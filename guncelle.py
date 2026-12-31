import csv
import io
import json
import urllib.request
from datetime import datetime, timezone

URLS = [
    "https://www.football-data.co.uk/mmz4281/2627/E0.csv",
    "https://www.football-data.co.uk/mmz4281/2526/E0.csv",
]

matches = []
used_url = None

for url in URLS:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            text = resp.read().decode("utf-8-sig", errors="replace")
        if "<html" in text[:200].lower():
            continue
        rows = list(csv.DictReader(io.StringIO(text)))
        if not rows:
            continue
        for i, r in enumerate(rows, 1):
            home = (r.get("HomeTeam") or "").strip()
            away = (r.get("AwayTeam") or "").strip()
            if not home or not away:
                continue
            matches.append({
                "id": i,
                "date": (r.get("Date") or "").strip(),
                "home": home,
                "away": away,
                "score": f"{(r.get('FTHG') or '').strip()}-{(r.get('FTAG') or '').strip()}".strip("-"),
                "home_corners": (r.get("HC") or "").strip(),
                "away_corners": (r.get("AC") or "").strip(),
                "home_yellow": (r.get("HY") or "").strip(),
                "away_yellow": (r.get("AY") or "").strip(),
                "home_red": (r.get("HR") or "").strip(),
                "away_red": (r.get("AR") or "").strip(),
            })
        if matches:
            used_url = url
            break
    except Exception as e:
        print("HATA:", url, e)

with open("stats.json", "w", encoding="utf-8") as f:
    json.dump({
        "updated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_url": used_url,
        "total_matches": len(matches),
        "matches": matches,
    }, f, ensure_ascii=False, indent=2)

print("BITTI:", len(matches))
