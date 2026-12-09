#!/usr/bin/env python3
"""Fetch, validate, allowlist, and snapshot Dotslug neutral registrar pricing."""

from __future__ import annotations

import csv
import datetime as dt
import io
import json
import pathlib
import sys
import urllib.error
import urllib.request

SOURCE_URL = "https://dotslug.com/data/registrar-pricing.json"
USER_AGENT = "dotslug-registrar-pricing-snapshot/1.0 (+https://github.com/dotslug/registrar-pricing)"
MIN_ROW_COUNT = 100

ROOT = pathlib.Path(__file__).resolve().parent.parent
LATEST_JSON = ROOT / "latest.json"
LATEST_CSV = ROOT / "latest.csv"
SNAPSHOTS_DIR = ROOT / "snapshots"

ROW_FIELDS = (
    "tld",
    "preset",
    "registrar",
    "registrarName",
    "firstYearUsd",
    "renewalUsd",
    "threeYearTotalUsd",
    "atCost",
    "renewalJumpPct",
    "verifiedDate",
    "note",
)

CSV_HEADERS = [
    "tld",
    "preset",
    "registrar",
    "registrar_name",
    "first_year_usd",
    "renewal_usd",
    "three_year_total_usd",
    "at_cost",
    "renewal_jump_pct",
    "verified_date",
    "note",
]


def is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def validate_date(value: object, field_name: str) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError(f"Missing or invalid {field_name}: {value!r}")
    dt.date.fromisoformat(value)
    return value


def normalize_row(raw: object, index: int) -> dict[str, object]:
    if not isinstance(raw, dict):
        raise ValueError(f"Row {index} is not an object")

    row: dict[str, object] = {k: raw.get(k) for k in ROW_FIELDS}

    for key in ("tld", "preset", "registrar", "registrarName"):
        val = row[key]
        if not isinstance(val, str) or not val.strip():
            raise ValueError(f"Row {index} invalid {key}: {val!r}")
        row[key] = val.strip()

    row["verifiedDate"] = validate_date(row["verifiedDate"], f"rows[{index}].verifiedDate")

    for key in ("firstYearUsd", "renewalUsd", "threeYearTotalUsd", "renewalJumpPct"):
        if not is_number(row[key]):
            raise ValueError(f"Row {index} non-numeric {key}: {row[key]!r}")

    if not isinstance(row["atCost"], bool):
        raise ValueError(f"Row {index} invalid atCost: {row['atCost']!r}")

    note = row["note"]
    if note is not None and not isinstance(note, str):
        raise ValueError(f"Row {index} invalid note: {note!r}")
    if isinstance(note, str):
        row["note"] = note.strip() or None

    return row


def fetch_json(url: str) -> dict[str, object]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            if resp.status != 200:
                raise RuntimeError(f"Unexpected HTTP status {resp.status} from {url}")
            body = resp.read().decode("utf-8")
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Failed to fetch {url}: {exc}") from exc

    parsed = json.loads(body)
    if not isinstance(parsed, dict):
        raise ValueError("Top-level JSON payload is not an object")
    return parsed


def build_payload(raw: dict[str, object]) -> tuple[dict[str, object], str]:
    currency = raw.get("currency")
    if currency != "USD":
        raise ValueError(f"Expected currency='USD', got {currency!r}")

    zero_affiliate = raw.get("zeroAffiliate")
    if zero_affiliate is not True:
        raise ValueError(f"Expected zeroAffiliate=true, got {zero_affiliate!r}")

    raw_rows = raw.get("rows")
    if not isinstance(raw_rows, list) or len(raw_rows) < MIN_ROW_COUNT:
        count = len(raw_rows) if isinstance(raw_rows, list) else type(raw_rows).__name__
        raise ValueError(f"Expected at least {MIN_ROW_COUNT} rows, got {count}")

    verified_date = validate_date(raw.get("verifiedDate"), "verifiedDate")
    rows = [normalize_row(item, idx) for idx, item in enumerate(raw_rows)]
    rows.sort(key=lambda r: (str(r["tld"]), str(r["registrar"])))

    tld_count = len({str(r["tld"]) for r in rows})
    registrar_count = len({str(r["registrar"]) for r in rows})

    payload: dict[str, object] = {
        "verifiedDate": verified_date,
        "currency": currency,
        "zeroAffiliate": zero_affiliate,
        "curatedTldCount": tld_count,
        "registrarCount": registrar_count,
        "rows": rows,
    }
    return payload, verified_date


def render_csv(rows: list[dict[str, object]]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(CSV_HEADERS)
    for row in rows:
        writer.writerow(
            [
                row["tld"],
                row["preset"],
                row["registrar"],
                row["registrarName"],
                f"{float(row['firstYearUsd']):.2f}",
                f"{float(row['renewalUsd']):.2f}",
                f"{float(row['threeYearTotalUsd']):.2f}",
                "true" if row["atCost"] else "false",
                f"{float(row['renewalJumpPct']):.1f}",
                row["verifiedDate"],
                "" if row["note"] is None else row["note"],
            ]
        )
    return buf.getvalue()


def main() -> int:
    raw = fetch_json(SOURCE_URL)
    payload, verified_date = build_payload(raw)
    json_text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    csv_text = render_csv(payload["rows"])  # type: ignore[arg-type]

    existing_json = LATEST_JSON.read_text(encoding="utf-8") if LATEST_JSON.exists() else None
    existing_csv = LATEST_CSV.read_text(encoding="utf-8") if LATEST_CSV.exists() else None

    if existing_json == json_text and existing_csv == csv_text:
        print("No pricing changes detected; skipping snapshot.")
        return 0

    SNAPSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    snap_json = SNAPSHOTS_DIR / f"{verified_date}.json"
    snap_csv = SNAPSHOTS_DIR / f"{verified_date}.csv"

    LATEST_JSON.write_text(json_text, encoding="utf-8")
    LATEST_CSV.write_text(csv_text, encoding="utf-8")
    snap_json.write_text(json_text, encoding="utf-8")
    snap_csv.write_text(csv_text, encoding="utf-8")

    print(
        f"Wrote snapshot {verified_date}: {len(payload['rows'])} rows "  # type: ignore[arg-type]
        f"({payload['curatedTldCount']} TLDs x {payload['registrarCount']} registrars)."
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
