# 深圳迷你仓地图 · Shenzhen mini-storage map

Searchable, self-contained HTML app comparing mini-storage (迷你仓) locations in Shenzhen:
Kaola Storage (迷你考拉仓) 33 stores + 安东易 / 大众 / CBD / 乐存乐库 / local operators.

**Open `index.html`** — no build step, no server needed. Internet is only required for the
OpenStreetMap basemap tiles; if Leaflet/tiles fail to load, the page falls back to an inline
SVG dot map and search/filter/list keep working.

## Features

- Full-text search over store name, brand, district, address, metro station, exit, line, price, walk distance
- Filters: metro-distance tier (★★★ ≤350m / ★★ 350–550m / ★ 550m+ / estimated), brand, district, metro line
- Leaflet map with brand-coloured markers, popups showing nearest metro station + exit, walk distance, ¥/m³/month reference price and address
- Click a list card → map flies to the store and opens its popup; click a marker → highlights the card
- Brand comparison panel + coverage-gap notes (which districts have no chain operator)

## Data caveats (important)

- Kaola does **not** publish per-store rates. The price column is a district-tier estimate
  (brand reference ¥50–150/m³/月; 1m³ unit ≈ ¥200–400/mo). Always confirm with the store.
- Coordinates for Kaola stores are approximated near the nearest metro station, not the exact door.
- Non-Kaola entries (`est:true`) are street/industrial-park level approximations and carry an 「估」 badge.
- The 大众迷你仓 list is a 2020--era store list — verify before visiting.
- Walk distances are map/property estimates, not surveyed.

## Files

| file | purpose |
|---|---|
| `index.html` | the whole app (inline CSS/JS, Leaflet from unpkg) |
| `other-providers-plan.md` | comparison plan for non-Kaola providers, site-selection logic, coverage gaps, data verification plan |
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
