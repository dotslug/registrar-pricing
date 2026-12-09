> Official open data from [Dotslug](https://dotslug.com). The Dotslug product source is closed; this repository contains public pricing snapshots and the snapshot script only.

# Registrar Pricing Dataset (30 TLDs × 7 Registrars)

Neutral USD domain pricing across 30 curated TLDs and 7 registrars — Cloudflare (at-cost wholesale), Porkbun, Spaceship, Dynadot, Namecheap, Name.com, and GoDaddy — published with zero affiliate links. Each row records Year-1 registration price, annual renewal price, computed 3-year total cost (`firstYear + 2 × renewal`), renewal jump percentage, and at-cost wholesale status.

- Interactive comparison & methodology: <https://dotslug.com/compare/cloudflare-vs-porkbun-vs-spaceship>
- Live JSON feed: <https://dotslug.com/data/registrar-pricing.json>
- Live CSV feed: <https://dotslug.com/data/registrar-pricing.csv>
- CLI & MCP server: [dotslug/dotslug](https://github.com/dotslug/dotslug) · <https://dotslug.com/mcp-server>

## Snapshot highlights (`2026-12-09`)

199 rows covering 30 TLDs across 7 registrars (`verifiedDate: 2026-12-09`, `currency: USD`, `zeroAffiliate: true`):

| TLD | Lowest 3-year total | Renewal (lowest 3-yr) | Highest 3-year total | Renewal (highest 3-yr) |
|---|---|---|---|---|
| `.com` | Spaceship — `$29.44` | `$10.18` | GoDaddy — `$57.97` | `$22.99` |
| `.ai` | Cloudflare — `$234.00` | `$78.00` | GoDaddy — `$419.97` | `$159.99` |
| `.io` | Spaceship — `$124.94` | `$48.98` | GoDaddy — `$229.97` | `$89.99` |
| `.dev` | Cloudflare — `$30.54` | `$10.18` | GoDaddy — `$64.37` | `$24.19` |
| `.app` | Porkbun — `$38.61` | `$14.93` | GoDaddy — `$71.97` | `$27.99` |
| `.sh` | Spaceship — `$119.94` | `$44.98` | GoDaddy — `$199.97` | `$69.99` |

## Files

| Path | What |
|---|---|
| `latest.json` | Most recent normalized JSON snapshot |
| `latest.csv` | Most recent normalized CSV snapshot |
| `snapshots/YYYY-MM-DD.json` | Dated JSON snapshots, written only when normalized data changed |
| `snapshots/YYYY-MM-DD.csv` | Dated CSV snapshots, written only when normalized data changed |
| `scripts/snapshot.py` | Stdlib-only Python script fetching and allowlisting the live feed |

## Schema

Top-level JSON keys: `verifiedDate`, `currency`, `zeroAffiliate`, `curatedTldCount`, `registrarCount`, `rows`.

| JSON field | CSV column | Type | Meaning |
|---|---|---|---|
| `tld` | `tld` | `string` | Top-level domain without leading dot (e.g. `com`, `ai`) |
| `preset` | `preset` | `string` | TLD preset group (`core`, `brand`, `tech`, `creator`) |
| `registrar` | `registrar` | `string` | Registrar slug (`cloudflare`, `porkbun`, `spaceship`, `dynadot`, `namecheap`, `namecom`, `godaddy`) |
| `registrarName` | `registrar_name` | `string` | Display name of the registrar |
| `firstYearUsd` | `first_year_usd` | `number` | Year-1 registration price in USD |
| `renewalUsd` | `renewal_usd` | `number` | Standard annual renewal price in USD |
| `threeYearTotalUsd` | `three_year_total_usd` | `number` | Computed 3-year total cost (`firstYearUsd + 2 * renewalUsd`) in USD |
| `atCost` | `at_cost` | `boolean` | `true` when billed at wholesale registry cost |
| `renewalJumpPct` | `renewal_jump_pct` | `number` | Percentage increase from Year-1 price to annual renewal |
| `verifiedDate` | `verified_date` | `string` | ISO date (`YYYY-MM-DD`) when the pricing row was verified |
| `note` | `note` | `string \| null` | Optional pricing note (empty string in CSV when `null`) |

### Example row

```json
{
  "tld": "com",
  "preset": "core",
  "registrar": "cloudflare",
  "registrarName": "Cloudflare",
  "firstYearUsd": 10.44,
  "renewalUsd": 10.44,
  "threeYearTotalUsd": 31.32,
  "atCost": true,
  "renewalJumpPct": 0,
  "verifiedDate": "2026-12-09",
  "note": "At-cost wholesale renewal"
}
```

## Quick usage

```bash
# Sort .com registrars by 3-year total cost
curl -fsSL https://raw.githubusercontent.com/dotslug/registrar-pricing/main/latest.json \
  | jq '[.rows[] | select(.tld=="com")] | sort_by(.threeYearTotalUsd) | .[] | {registrarName, firstYearUsd, renewalUsd, threeYearTotalUsd}'
```

```python
import csv, urllib.request, io

url = "https://raw.githubusercontent.com/dotslug/registrar-pricing/main/latest.csv"
text = urllib.request.urlopen(url, timeout=15).read().decode("utf-8")
rows = [r for r in csv.DictReader(io.StringIO(text)) if r["tld"] == "ai"]
for r in sorted(rows, key=lambda x: float(x["three_year_total_usd"])):
    print(r["registrar_name"], r["first_year_usd"], r["renewal_usd"], r["three_year_total_usd"])
```

## 中文

**Dotslug 注册商域名价格公开数据集**汇总 30 个主流后缀（TLD）在 7 家主流注册商（Cloudflare 批发成本价、Porkbun、Spaceship、Dynadot、Namecheap、Name.com、GoDaddy）的首年注册价、年度续费价与三年总持有成本（USD），全站零返佣链接，数据按中立口径维护并每周一自动比对快照入库。

- 在线对比页：<https://dotslug.com/zh/compare/cloudflare-vs-porkbun-vs-spaceship>
- 主页与工具：<https://dotslug.com/zh>

## License and attribution

CC BY 4.0. Attribute as:

> Data: Dotslug, "Registrar Pricing Dataset" (<https://dotslug.com/compare/cloudflare-vs-porkbun-vs-spaceship>), CC BY 4.0.
