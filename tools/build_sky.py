"""Build data/sky.json: bright stars and constellation figures for the Tonight sky map and Connect the Stars.

Sources (see data/SOURCES.md):
  * Stars: Yale Bright Star Catalogue, 5th revised edition (Hoffleit & Warren 1991), public domain,
    from the Harvard-Smithsonian mirror http://tdc-www.harvard.edu/catalogs/bsc5.dat.gz
  * Constellation figures and names (English, Hindi): d3-celestial by Olaf Frohn, BSD 3-Clause,
    https://github.com/ofrohn/d3-celestial (data/constellations.lines.json, data/constellations.json)
  * Proper names of the 38 brightest stars: the STARS list already in tonight.html.

Every vertex of a figure is snapped to the nearest catalogue star (it must be within 0.3 degrees, or the
build fails), so the page can draw lines between real stars and score a player's lines star by star.

Run:  py tools/build_sky.py            (downloads)
      py tools/build_sky.py --from DIR  (uses bsc5.dat.gz, constellations.lines.json, constellations.json in DIR)
"""
import gzip, io, json, math, os, re, sys, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
URLS = {
    "bsc5.dat.gz": "http://tdc-www.harvard.edu/catalogs/bsc5.dat.gz",
    "constellations.lines.json": "https://raw.githubusercontent.com/ofrohn/d3-celestial/master/data/constellations.lines.json",
    "constellations.json": "https://raw.githubusercontent.com/ofrohn/d3-celestial/master/data/constellations.json",
}
MAG_LIMIT = 5.0  # naked-eye from a suburb; fainter stars are kept only if a figure uses them


def fetch(name, src):
    if src:
        return (Path(src) / name).read_bytes()
    with urllib.request.urlopen(URLS[name], timeout=120) as r:
        return r.read()


def stars_from_bsc(raw):
    out = []
    for line in gzip.decompress(raw).decode("latin-1").splitlines():
        line = line.ljust(197)
        if not line[75:77].strip() or not line[102:107].strip():
            continue  # a few entries (novae, galaxies) have no position or magnitude
        if line[0:4].strip() == "5958":
            continue  # T CrB: the catalogue keeps its 1946 outburst brightness (mag 2); it is normally about mag 10
        ra = (int(line[75:77]) + int(line[77:79]) / 60 + float(line[79:83]) / 3600) * 15
        dec = int(line[84:86]) + int(line[86:88]) / 60 + int(line[88:90]) / 3600
        if line[83] == "-":
            dec = -dec
        bv = line[109:114].strip()
        out.append({"hr": int(line[0:4]), "ra": ra, "dec": dec, "mag": float(line[102:107]),
                    "bv": float(bv) if bv else None, "nm": line[4:14].strip()})
    return out


def vec(ra, dec):
    a, d = math.radians(ra), math.radians(dec)
    return (math.cos(d) * math.cos(a), math.cos(d) * math.sin(a), math.sin(d))


def sep(u, v):
    return math.degrees(math.acos(max(-1.0, min(1.0, u[0] * v[0] + u[1] * v[1] + u[2] * v[2]))))


def main():
    src = sys.argv[sys.argv.index("--from") + 1] if "--from" in sys.argv else None
    cat = stars_from_bsc(fetch("bsc5.dat.gz", src))
    lines = json.loads(fetch("constellations.lines.json", src))
    meta = {f["id"]: f for f in json.loads(fetch("constellations.json", src))["features"]}
    for s in cat:
        s["v"] = vec(s["ra"], s["dec"])
    # a coarse grid so snapping 900 vertices against 9,000 stars stays fast
    grid = {}
    for i, s in enumerate(cat):
        grid.setdefault((int(s["dec"] + 90) // 2), []).append(i)

    def nearest(ra, dec):
        v, band, best = vec(ra, dec), int(dec + 90) // 2, (99.0, None)
        for b in (band - 1, band, band + 1):
            for i in grid.get(b, []):
                d = sep(v, cat[i]["v"])
                if d < best[0]:
                    best = (d, i)
        return best

    used, figs, worst = set(), [], 0.0
    for f in lines["features"]:
        polys = []
        for poly in f["geometry"]["coordinates"]:
            idx = []
            for ra, dec in poly:
                d, i = nearest(ra % 360, dec)
                worst = max(worst, d)
                if d > 0.3:
                    raise SystemExit(f"{f['id']}: no catalogue star within 0.3 deg of {ra},{dec} (nearest {d:.2f})")
                idx.append(i)
                used.add(i)
            polys.append(idx)
        figs.append((f["id"], polys))
    keep = sorted(i for i, s in enumerate(cat) if s["mag"] <= MAG_LIMIT or i in used)
    newi = {old: n for n, old in enumerate(keep)}
    # proper names: the brightest stars, from tonight.html's own list
    t = (HERE / "tonight.html").read_text(encoding="utf-8")
    names = {}
    for n, ra, dec, m in re.findall(r"\['([^']+)',([\d.\-]+),([\d.\-]+),([\d.\-]+)\]", t[t.index("const STARS="):t.index("]];", t.index("const STARS=")) + 2]):
        d, i = nearest(float(ra), float(dec))
        if d < 0.2 and i in newi:
            names[newi[i]] = n
    con = []
    for cid, polys in figs:
        m = meta[cid]["properties"]
        p = meta[cid]["geometry"]["coordinates"]
        con.append({"id": cid, "n": m["name"], "en": m.get("en") or m["name"], "hi": m.get("hi", ""), "r": int(m.get("rank", 3)),
                    "p": [round(p[0] % 360, 2), round(p[1], 2)], "l": [[newi[i] for i in poly] for poly in polys]})
    out = {
        "about": "Stars: Yale Bright Star Catalogue 5th rev. ed. (public domain), naked-eye to magnitude %.1f plus fainter figure stars. "
                 "Figures and names: d3-celestial by Olaf Frohn (BSD 3-Clause). Built by tools/build_sky.py." % MAG_LIMIT,
        "s": [[round(cat[i]["ra"], 2), round(cat[i]["dec"], 2), round(cat[i]["mag"], 2),
               None if cat[i]["bv"] is None else round(cat[i]["bv"], 2)] for i in keep],
        "n": {str(k): v for k, v in sorted(names.items())},
        "c": con,
    }
    (HERE / "data" / "sky.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"sky.json: {len(keep)} stars, {len(con)} figures, {sum(len(p) - 1 for c in con for p in c['l'])} lines, "
          f"{len(names)} named, worst snap {worst:.3f} deg")


if __name__ == "__main__":
    main()
