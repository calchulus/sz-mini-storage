# 深圳迷你仓地图 · Shenzhen mini-storage map

Searchable, self-contained HTML app comparing mini-storage (迷你仓) locations in Shenzhen:
Kaola Storage (迷你考拉仓) 33 stores + 安东易 / 大众 / CBD / 乐存乐库 / local operators.

**Open `index.html`** — no build step, no server needed. Internet is only required for the
OpenStreetMap basemap tiles; if Leaflet/tiles fail to load, the page falls back to an inline
SVG dot map and search/filter/list keep working.

## Features

- **Bilingual 中文 / English** — toggle at the top right (choice remembered via localStorage). All 78 store names + addresses, stations, exits, brand cards, notes and methodology are translated; search matches both languages in either mode.
- **Ranking & shortlisting** — default "Recommended" sort scores every store (walk distance + midpoint price + verified bonus, max 85) and badges the top 3 🏅; also sort by nearest walk / cheapest / priciest. Extra filters: max walk (≤350m / ≤550m / ≤1km), max price (≤¥100 / ¥130 / ¥150 per m³/mo midpoint), "Verified only" (hides estimated/unverified entries), and one-click Reset.
- Full-text search over store name, brand, district, address, metro station, exit, line, price, walk distance
- Filters: metro-distance tier (★★★ ≤350m / ★★ 350–550m / ★ 550m+ / estimated), brand, district, metro line
- Leaflet map with brand-coloured markers, popups showing nearest metro station + exit, walk distance, ¥/m³/month reference price and address
- Click a list card → map flies to the store and opens its popup; click a marker → highlights the card
- Brand comparison panel + coverage-gap notes (which districts have no chain operator)

## Data caveats (important)

- Kaola does **not** publish per-store rates. The price column is a district-tier estimate
  (brand reference ¥50–150/m³/月; 1m³ unit ≈ ¥200–400/mo). Always confirm with the store.
- Coordinates for Kaola stores are approximated near the nearest metro station, not the exact door.
- Non-Kaola entries are now OSM-verified: station, exit, metro lines and walk distance come from
  OpenStreetMap subway entrances (1,613 nodes in Shenzhen) + OSRM foot routing. 29 of 44 stores are
  located at building/street level in OSM; the remaining 15 are industrial-park level and keep an 「估」 badge.
- The 大众迷你仓 list is a 2020--era store list — verify before visiting.
- Walk distances are map/property estimates, not surveyed.

## Files

| file | purpose |
|---|---|
| `index.html` | the whole app (inline CSS/JS, Leaflet from unpkg) |
| `other-providers-plan.md` | comparison plan for non-Kaola providers, site-selection logic, coverage gaps, data verification plan |
| `tools/refresh_osm.py` | re-derives station / exit / line / walk distance from OSM + OSRM |
| `data/osm_metrics.json` | output of the above (per-store st/exit/line/walk/tier/source) |
| `.nojekyll` | lets GitHub Pages serve the folder as-is |

## Publish on GitHub Pages

```bash
git remote add origin git@github.com:<you>/<repo>.git
git push -u origin main
# repo → Settings → Pages → Source: Deploy from branch → main / (root)
```

## Sources

- 考拉仓: kaolacang.com (articles 61259 / 61135 / 56706), m.iecity.com/shenzhen/brand/7155.html (addresses)
- 安东易: antoncc.cn/index/9 (官网位置分布, 11 Shenzhen stores)
- CBD迷你仓: cbdmnc.com, cbdmnc.com/self-storage-shenzhen-locations/ (4 Shenzhen stores, 66–99 元/m³/月, 14-day min)
- 大众迷你仓: dzmnc.com, m.dzmnc.com; store addresses via xuncangji.com/brand/id/33.html
- 乐存乐库: xuncangji.com/brand/id/37.html (4 Shenzhen stores)
- Market/pricing context: 36kr, chyxx.com 2025 industry report, cbdmnc.com pricing FAQ

## Accuracy pass (non-Kaola)

Method (reproducible: `python3 tools/refresh_osm.py`):

1. **Entrances** — all 1,613 `railway=subway_entrance` nodes in Shenzhen; 1,589 mapped to one of 396 stations, exit letter taken from `ref`.
2. **Nearest exit** — the two nearest distinct exits by straight line are both routed with OSRM `routed-foot`; the shorter walking route wins, so the result is a walk, not a straight line.
3. **Lines** — derived from `route=subway` relations (2/8 shown merged because they run through).
4. **Store coordinates** — building/road name from the address looked up in OSM (兴华工业大厦8栋, 利嘉大厦, 海连大厦, 华发大厦, 曦湾华府, 官龙村第一工业区, 莲塘第一工业区, 天安云谷, 华南城…). 29/44 hit at building level.
5. **Walk distance** — 26 of those use the routed distance (`~xxx m`); area-level points or implausible detours (>2.6× straight line) fall back to straight-line ×1.3 and stay flagged 「估」.

Corrections this produced (vs the first estimate pass):

| Store | Old guess | Verified |
|---|---|---|
| 大众·兴华/乐存乐库·蛇口 | 水湾/东角头 0.6–0.9km | **花果山站 A口, ~126m** |
| 大众·沙嘴3店 | 沙尾 50–150m | 沙尾站 C口, ~112m (listing said D口 50m) |
| 大众·华发大厦 (华强北) | 华强北 0.2–0.5km | **燕南站 C口, ~173m** |
| 大众·莲塘 | 0.6–1.0km | 莲塘站 A口, ~157m |
| 大众·白石龙 | “B口 100m” (listing) | 白石龙站 A口, ~310m |
| CBD·华南城 | 0.6–1.2km | 华南城站 A口, ~95m |
| CBD·老街 | 0.3–0.6km | 湖贝站 E口, ~100m |
| CBD·红岭北 | 0.3–0.6km | 园岭站 D口, ~240m |
| 安东易·南山大道 | 0.6–0.9km | **桃园站 F口, ~99m** |
| 安东易·福田车公庙 | 0.3–0.5km | 车公庙站 J1口, ~234m |

Still approximate and next steps to tighten:

- 15 area-level points (安东易龙华/笋岗/龙岗, 大众八卦岭615/西乡/民治/宝安35区/笋岗/蛇口华达, CBD红岭北/老街, 乐存乐库八卦岭/车公庙/南山, 好方便上塘) — need a door-plate geocoder with a key (Amap/Tencent Web Service) or a manual pin.
- 大众 list is 2020-era; some stores may have closed → confirm via 4008-333-083 or the mini-program before any trip.
- CBD publishes only the road name; door plate lives in its mini-program.
- Kaola coordinates are still placed near the nearest metro station rather than the building — same pipeline can be applied once exact door plates are collected from the mini-program.
- Price bands remain public-range references, never per-store quotes.
