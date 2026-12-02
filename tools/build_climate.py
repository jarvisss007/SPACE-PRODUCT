"""Climate history packs for the Weather & Climate page (weather.html).

For each city in My Space's list, fetch ERA5 daily max/min temperature and rain from 1940 to the end of the
last full year (Open-Meteo historical API) and save it compactly as data/climate/<slug>.json. The history
never changes, so a pack is built once; this script only fills packs that are missing.

Open-Meteo's free limits are 600 calls a minute, 5,000 an hour and 10,000 a day, and one 86-year pull of
three variables costs about 680 calls. So: at most --max packs a run, with a pause between them.

    py tools/build_climate.py --max 6          (the daily refresh workflow runs this)

Encoding (to keep each pack near 190 KB): every value becomes fixed-width base-36 text, one string per
year. Temperatures: tenths of a degree + 500, two characters ("zz" = missing). Rain: tenths of a mm,
three characters ("zzz" = missing). Day 1 of each string is 1 January.
"""
import json, re, sys, time, urllib.request, datetime as dt
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
OUT = HERE / "data" / "climate"
FIRST = 1940


def cities():
    src = (HERE / "me.html").read_text(encoding="utf-8")
    i = src.index("CITY=[")
    j = src.index("]];", i) + 2
    arr = src[i + 5:j].replace("IN]", "'Asia/Kolkata']").replace(",IN,", ",'Asia/Kolkata',")
    return [(c[0], float(c[1]), float(c[2]), c[3]) for c in json.loads(arr.replace("'", '"'))]


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def b36(n, w):
    s = ""
    for _ in range(w):
        n, r = divmod(n, 36)
        s = "0123456789abcdefghijklmnopqrstuvwxyz"[r] + s
    return s


def enc(v, w, scale, off):
    if v is None:
        return "z" * w
    n = int(round(v * scale)) + off
    return b36(max(0, min(36 ** w - 2, n)), w)


def build(name, lat, lon, tz, last_year):
    url = ("https://archive-api.open-meteo.com/v1/archive?latitude=%.2f&longitude=%.2f&start_date=%d-01-01&end_date=%d-12-31"
           "&daily=temperature_2m_max,temperature_2m_min,precipitation_sum&timezone=%s") % (lat, lon, FIRST, last_year, tz)
    req = urllib.request.Request(url, headers={"User-Agent": "golapada-climate-pack"})
    with urllib.request.urlopen(req, timeout=600) as r:
        d = json.load(r)
    days = d["daily"]["time"]
    tx, tn, pr = (d["daily"][k] for k in ("temperature_2m_max", "temperature_2m_min", "precipitation_sum"))
    pack = {"city": name, "lat": lat, "lon": lon, "tz": tz,
            "grid": {"lat": d["latitude"], "lon": d["longitude"], "elev": d.get("elevation")},
            "source": "ERA5 reanalysis (Copernicus Climate Change Service) via the Open-Meteo historical weather API",
            "built": dt.date.today().isoformat(), "from": FIRST, "to": last_year, "tx": {}, "tn": {}, "pr": {}}
    for k, (arr, w, sc, off) in {"tx": (tx, 2, 10, 500), "tn": (tn, 2, 10, 500), "pr": (pr, 3, 10, 0)}.items():
        by = {}
        for day, v in zip(days, arr):
            if k == "pr" and v is not None and v < 0:
                v = 0.0  # tiny negative rain is a rounding artefact
            by.setdefault(day[:4], []).append(enc(v, w, sc, off))
        pack[k] = {y: "".join(v) for y, v in by.items()}
    return pack


def main():
    mx = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 6
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    last_year = dt.date.today().year - 1
    OUT.mkdir(parents=True, exist_ok=True)
    done = 0
    for name, lat, lon, tz in cities():
        f = OUT / (slug(name) + ".json")
        if f.exists() or (only and slug(name) not in only):
            continue
        if done >= mx:
            break
        if done:
            time.sleep(75)  # stay under 600 calls a minute
        try:
            p = build(name, lat, lon, tz, last_year)
        except Exception as e:  # a failed city is tried again next run
            print(f"climate pack {name}: failed ({e})")
            continue
        f.write_text(json.dumps(p, separators=(",", ":")), encoding="utf-8")
        print(f"climate pack {name}: {f.stat().st_size // 1024} KB, {p['from']}-{p['to']}")
        done += 1
    have = sorted(x.stem for x in OUT.glob("*.json") if x.stem != "index")
    (OUT / "index.json").write_text(json.dumps({"cities": have}, separators=(",", ":")), encoding="utf-8")
    print(f"climate packs ready: {len(have)} of {len(cities())}")


if __name__ == "__main__":
    main()
