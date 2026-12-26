#!/usr/bin/env python3
"""Refresh non-Kaola accuracy fields from OpenStreetMap + OSRM.

What it does
------------
1. Pulls every `railway=subway_entrance` node in Shenzhen (Overpass) and maps it to
   the nearest subway station node -> (station name, exit ref).
2. Pulls `route=subway` relations and maps station name -> line numbers (`ref`).
3. For each non-Kaola store (STORES below, coordinates taken from an OSM name match
   where src="osm", or an area-level point where src="grp"), routes on foot (OSRM
   routed-foot) to the two closest candidate exits and keeps the shortest.
4. Writes data/osm_metrics.json: st / exit / line / walk / tier / kind.

Usage:  python3 tools/refresh_osm.py    (needs network; ~3-5 min)
Then merge the JSON into the DATA rows of index.html (see README).
"""
import json, math, os, re, time, urllib.parse, urllib.request

OUT = os.path.join(os.path.dirname(__file__), "..", "data", "osm_metrics.json")
OVERPASS = "https://overpass-api.de/api/interpreter"
FOOT = "https://routing.openstreetmap.de/routed-foot/route/v1/foot/{lng1},{lat1};{lng2},{lat2}?overview=false"
UA = {"User-Agent": "sz-mini-storage-map/1.0 (data refresh)"}

# id -> (brand, label, lat, lng, coord source). src="osm" = building/road level match in OSM,
# src="grp" = industrial-park / street level approximation (stays flagged as estimate in the UI).
STORES = {
    201: ("安东易", "南山侨城", 22.55324, 113.97705, "osm"),
    202: ("安东易", "罗湖", 22.53517, 114.10710, "osm"),
    203: ("安东易", "龙华上芬", 22.64200, 114.00400, "grp"),
    204: ("安东易", "南山大道", 22.53292, 113.91976, "osm"),
    205: ("安东易", "牛成村", 22.61500, 113.92500, "grp"),
    206: ("安东易", "蛇口东角头", 22.49204, 113.93005, "osm"),
    207: ("安东易", "宝安固戍", 22.59822, 113.84687, "osm"),
    208: ("安东易", "福田车公庙", 22.53780, 114.02472, "osm"),
    209: ("安东易", "笋岗", 22.56150, 114.10100, "grp"),
    210: ("安东易", "高新南一道", 22.54184, 113.94809, "osm"),
    211: ("安东易", "龙岗龙平西路", 22.73323, 114.24043, "grp"),
    301: ("大众", "白石龙阳光新苑", 22.60390, 114.03491, "osm"),
    302: ("大众", "沙嘴绿景花园", 22.52455, 114.03786, "osm"),
    303: ("大众", "八卦岭利嘉大厦", 22.56809, 114.09686, "osm"),
    304: ("大众", "八卦岭利嘉大厦5F", 22.56809, 114.09686, "osm"),
    305: ("大众", "泰然七路", 22.53436, 114.02243, "osm"),
    306: ("大众", "海月曦湾华府", 22.50447, 113.93642, "osm"),
    307: ("大众", "侨深路", 22.55290, 113.97848, "osm"),
    308: ("大众", "马家龙工业区", 22.55326, 113.92119, "osm"),
    309: ("大众", "沙头角恩上路", 22.55484, 114.22399, "osm"),
    310: ("大众", "官龙村第一工业区", 22.58948, 113.94281, "osm"),
    311: ("大众", "布吉宝丽路", 22.59807, 114.10619, "osm"),
    312: ("大众", "兴华工业大厦", 22.49639, 113.91430, "osm"),
    313: ("大众", "福景路", 22.53887, 114.07962, "osm"),
    314: ("大众", "八卦岭615栋", 22.56180, 114.09320, "grp"),
    315: ("大众", "华发大厦", 22.54866, 114.08482, "osm"),
    316: ("大众", "海连大厦", 22.54708, 114.06508, "osm"),
    317: ("大众", "西乡银田文乐", 22.57050, 113.87150, "grp"),
    318: ("大众", "民治深惠园", 22.61820, 114.03900, "grp"),
    319: ("大众", "宝安35区同昌路", 22.57450, 113.89500, "grp"),
    320: ("大众", "布心安琪大厦", 22.58186, 114.13849, "osm"),
    321: ("大众", "莲塘第一工业区", 22.56783, 114.17011, "osm"),
    322: ("大众", "笋岗桃园路", 22.56150, 114.10100, "grp"),
    323: ("大众", "草埔万城工业区", 22.58960, 114.11936, "osm"),
    324: ("大众", "蛇口华达工业大厦", 22.49400, 113.91450, "grp"),
    401: ("CBD", "红岭北路", 22.56033, 114.09937, "grp"),
    402: ("CBD", "老街深南东路", 22.54729, 114.11780, "grp"),
    403: ("CBD", "天安云谷", 22.66333, 114.06270, "osm"),
    404: ("CBD", "华南城", 22.67856, 114.11721, "osm"),
    501: ("乐存乐库", "八卦岭429栋", 22.56350, 114.09350, "grp"),
    502: ("乐存乐库", "泰然工贸园205栋", 22.53440, 114.02430, "grp"),
    503: ("乐存乐库", "金龙工业城", 22.55050, 113.92850, "grp"),
    504: ("乐存乐库", "兴华工业大厦8栋", 22.49639, 113.91430, "osm"),
    601: ("其他", "上塘第五工业区", 22.64000, 114.01100, "grp"),
    602: ("其他", "桃源长源社区", 22.59869, 114.00589, "osm"),
}

SZ_AREA = 'area["name"="深圳市"]["boundary"="administrative"]->.a;'


def hav(a, b):
    R = 6371000
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dp, dl = p2 - p1, math.radians(b[1] - a[1])
    x = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(x))


def overpass(query):
    req = urllib.request.Request(OVERPASS, data=("data=" + urllib.parse.quote(query)).encode(), headers=UA)
    with urllib.request.urlopen(req, timeout=240) as r:
        return json.load(r)["elements"]


def foot(a, b):
    url = FOOT.format(lat1=a[0], lng1=a[1], lat2=b[0], lng2=b[1])
    for _ in range(3):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=25))
            if r.get("code") == "Ok":
                return r["routes"][0]["distance"]
        except Exception:
            time.sleep(2)
    return None


def main():
    stations = []
    for x in overpass('[out:json][timeout:150];%s(nwr["railway"="station"]["subway"="yes"](area.a);'
                      'nwr["public_transport"="station"]["subway"="yes"](area.a););out center tags;' % SZ_AREA):
        t = x.get("tags", {})
        la = x.get("lat") or x.get("center", {}).get("lat")
        lo = x.get("lon") or x.get("center", {}).get("lon")
        if t.get("name") and la:
            stations.append((t["name"], la, lo))

    entr = []
    for x in overpass('[out:json][timeout=150];%s(node["railway"="subway_entrance"](area.a););out;' % SZ_AREA):
        t, la, lo = x.get("tags", {}), x.get("lat"), x.get("lon")
        if la is None:
            continue
        ref = (t.get("ref") or "").strip()
        if not ref:
            m = re.search(r"([A-Za-z]?\d*[A-Za-z]?)出口", t.get("name", ""))
            ref = m.group(1) if m else ""
        st = min(stations, key=lambda s: hav((la, lo), (s[1], s[2])))
        if hav((la, lo), (st[1], st[2])) < 450:
            entr.append({"lat": la, "lon": lo, "exit": ref, "station": st[0]})

    # station -> line numbers from route relations
    rels = overpass('[out:json][timeout:150];%s(rel["route"="subway"](area.a););out body;' % SZ_AREA)
    ids = {str(m["ref"]) for r in rels for m in r.get("members", []) if m["type"] == "node"}
    stop_names = {}
    for x in overpass("[out:json][timeout:150];node(id:%s);out tags;" % ",".join(ids)):
        stop_names[x["id"]] = x.get("tags", {}).get("name")
    lines = {}
    for r in rels:
        ref = r.get("tags", {}).get("ref", "")
        for m in r.get("members", []):
            n = stop_names.get(m["ref"])
            if m["type"] == "node" and n:
                lines.setdefault(n, set()).update(ref.split(";"))

    out = {}
    for sid, (brand, tag, la, lo, src) in STORES.items():
        cands, seen = [], set()
        for c in sorted(entr, key=lambda e: hav((la, lo), (e["lat"], e["lon"]))):
            k = (c["station"], c["exit"])
            if k in seen:
                continue
            seen.add(k)
            cands.append(c)
            if len(cands) == 2:
                break
        straight = round(hav((la, lo), (cands[0]["lat"], cands[0]["lon"])))
        best = None
        for c in cands:
            w = foot((la, lo), (c["lat"], c["lon"]))
            time.sleep(0.5)
            if w is not None and (best is None or w < best[1]):
                best = (c, w)
        if not best:
            continue
        c, route = best
        ok = src == "osm" and straight and route <= 2.6 * straight and route <= 2500
        walk = round(route) if ok else int(round(straight * 1.3 / 10) * 10)
        tier = (1 if walk <= 350 else 2 if walk <= 550 else 3) if ok else 4
        out[sid] = {"brand": brand, "tag": tag, "lat": round(la, 5), "lng": round(lo, 5), "src": src,
                    "st": c["station"], "exit": c["exit"],
                    "line": "/".join(sorted(lines.get(c["station"], []), key=lambda v: (len(v), v))) or "?",
                    "walk": walk, "straight": straight, "kind": "route" if ok else "est", "tier": tier,
                    "walk_min": max(1, round(walk / 80))}

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote", OUT, len(out), "stores")


if __name__ == "__main__":
    main()
