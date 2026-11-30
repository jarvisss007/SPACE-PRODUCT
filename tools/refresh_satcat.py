"""Count what is in orbit, from CelesTrak's public satellite catalogue (SATCAT).

The catalogue lists every object the US Space Force has tracked since Sputnik:
satellites, spent rocket stages and debris, with owner, launch date, orbit and
whether it has come down. It is several megabytes, so this script keeps only a
small summary in data/satcat.json for Space in Numbers. It changes nothing if
the download fails or looks wrong, so a bad day at CelesTrak never breaks the site.

Run:  py -I tools/refresh_satcat.py      (then: py -I build_site.py)
"""
from pathlib import Path
from datetime import datetime, timezone
import collections
import csv
import io
import json
import sys
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "satcat.json"
URL = "https://celestrak.org/pub/satcat.csv"
UA = {"User-Agent": "golapada-space-in-numbers/1.0 (daily public snapshot)"}
ACTIVE = set("+PBSX")  # operational, partly operational, backup, spare, extended mission


def main() -> int:
    try:
        req = urllib.request.Request(URL, headers=UA)
        with urllib.request.urlopen(req, timeout=120) as r:
            text = r.read().decode("utf-8", "replace")
        rows = list(csv.DictReader(io.StringIO(text)))
    except Exception as e:  # keep yesterday's numbers
        print("satcat: download failed, keeping the old summary:", e)
        return 0
    if len(rows) < 50000 or "OBJECT_TYPE" not in rows[0]:
        print("satcat: the catalogue looks wrong, keeping the old summary")
        return 0

    num = lambda s: float(s) if s not in ("", None) else None
    year = datetime.now(timezone.utc).year
    up = [r for r in rows if not r["DECAY_DATE"] and r["ORBIT_CENTER"] == "EA" and r["ORBIT_TYPE"] in ("ORB", "DOC")]
    pay = [r for r in up if r["OBJECT_TYPE"] == "PAY"]
    act = [r for r in pay if r["OPS_STATUS_CODE"] in ACTIVE]

    def band(r):
        ap, pe, per = num(r["APOGEE"]), num(r["PERIGEE"]), num(r["PERIOD"])
        if ap is None or pe is None:
            return "Unknown"
        if ap < 2000:
            return "Low Earth orbit"
        if per and 1430 <= per <= 1442 and pe > 34000:
            return "Geostationary"
        if pe < 2000:
            return "Elliptical"
        if ap < 35000:
            return "Medium Earth orbit"
        return "High orbit"

    def find(norad):
        return next((r for r in rows if r["NORAD_CAT_ID"] == str(norad)), {})

    def brief(r):
        return {k: r.get(k, "") for k in ("OBJECT_NAME", "OWNER", "LAUNCH_DATE", "DECAY_DATE", "OBJECT_TYPE")}

    ind_ever = [r for r in rows if r["OWNER"] == "IND" and r["OBJECT_TYPE"] == "PAY"]
    s = {
        "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        "catalogued": len(rows),
        "up": len(up),
        "type": collections.Counter(r["OBJECT_TYPE"] for r in up).most_common(),
        "pay": len(pay),
        "active": len(act),
        "owner": collections.Counter(r["OWNER"] for r in act).most_common(12),
        "band": collections.Counter(band(r) for r in act).most_common(),
        "starlink": sum(1 for r in act if r["OBJECT_NAME"].startswith("STARLINK")),
        "oneweb": sum(1 for r in act if r["OBJECT_NAME"].startswith("ONEWEB")),
        "perYear": [[y, sum(1 for r in rows if r["OBJECT_TYPE"] == "PAY" and r["LAUNCH_DATE"][:4] == str(y))] for y in range(year - 15, year + 1)],
        "payAll": [[y, sum(1 for r in rows if r["OBJECT_TYPE"] == "PAY" and r["LAUNCH_DATE"][:4] == str(y))] for y in range(1957, year + 1)],
        "downThisYear": sum(1 for r in rows if r["DECAY_DATE"][:4] == str(year)),
        "downPayThisYear": sum(1 for r in rows if r["DECAY_DATE"][:4] == str(year) and r["OBJECT_TYPE"] == "PAY"),
        "beyond": collections.Counter(r["ORBIT_CENTER"] for r in rows if r["ORBIT_CENTER"] not in ("EA", "") and not r["DECAY_DATE"]).most_common(8),
        "india": {"ever": len(ind_ever), "up": sum(1 for r in pay if r["OWNER"] == "IND"),
                  "active": sum(1 for r in act if r["OWNER"] == "IND"),
                  "first": brief(min(ind_ever, key=lambda r: r["LAUNCH_DATE"])) if ind_ever else {}},
        # fixed facts used as checks that the catalogue is being read correctly
        "probe": {"1": brief(find(1)), "2": brief(find(2)), "25544": brief(find(25544)), "7752": brief(find(7752))},
    }
    OUT.write_text(json.dumps(s, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"satcat: {s['catalogued']} catalogued, {s['up']} in orbit, {s['active']} working satellites")
    return 0


if __name__ == "__main__":
    sys.exit(main())
