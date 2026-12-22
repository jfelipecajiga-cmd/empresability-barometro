"""Independent daily global climate signal. Never reads or writes barometer-latest.json."""
import argparse
import csv
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import hashlib
import io
import json
import os
from pathlib import Path
import re
from urllib.request import Request, urlopen

URL = "https://sites.ecmwf.int/data/climatepulse/data/series/era5_daily_series_2t_global.csv"
SOURCE = "Copernicus Climate Change Service (C3S) / ECMWF · ERA5 Climate Pulse"
FIELDS = ["date", "2t", "clim_91-20", "ano_91-20", "status"]
MONTHS = {m: i for i, m in enumerate(("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"), 1)}
MAX_BYTES = 6_000_000


def parse(raw: bytes, checked: datetime, *, excerpt=False):
    """Strict parsing; only a complete contiguous latest seven days are used."""
    if checked.tzinfo is None:
        raise ValueError("Timezone required")
    today = checked.astimezone(timezone.utc).date()
    lines = raw.decode("utf-8-sig").splitlines()
    updates = [x for x in lines if x.startswith("# Last updated:")]
    if len(updates) != 1:
        raise ValueError("Missing or ambiguous source update")
    match = re.fullmatch(r"# Last updated: (\d{1,2}) ([A-Za-z]{3}) (\d{4})", updates[0])
    if not match or match[2] not in MONTHS:
        raise ValueError("Unknown source date format")
    release = date(int(match[3]), MONTHS[match[2]], int(match[1]))
    reader = csv.DictReader(io.StringIO("\n".join(x for x in lines if x and not x.startswith("#"))))
    if reader.fieldnames != FIELDS:
        raise ValueError("Unexpected CSV schema")
    rows = {}
    for row in reader:
        if None in row or any(row[k] is None for k in FIELDS):
            raise ValueError("Malformed row")
        d = date.fromisoformat(row["date"])
        if d in rows:
            raise ValueError("Duplicate day")
        try:
            absolute, normal, anomaly = (Decimal(row[k]) for k in FIELDS[1:4])
        except InvalidOperation as e:
            raise ValueError("Invalid numeric value") from e
        if not all(n.is_finite() for n in (absolute, normal, anomaly)):
            raise ValueError("Non-finite value")
        if not (-30 < absolute < 50 and -30 < normal < 50 and -10 < anomaly < 10):
            raise ValueError("Out-of-range global temperatures")
        if abs(absolute-normal-anomaly) > Decimal("0.002"):
            raise ValueError("Inconsistent anomaly")
        if row["status"] not in ("FINAL", "PRELIMINARY"):
            raise ValueError("Unexpected producer status")
        rows[d] = (absolute, normal, anomaly, row["status"])
    if not rows or (not excerpt and len(rows) < 25_000):
        raise ValueError("Source unexpectedly incomplete")
    latest = max(rows)
    if latest > release or release > today or (today-latest).days > 7:
        raise ValueError("Future date or stale source")
    days = [latest-timedelta(days=i) for i in range(6, -1, -1)]
    if any(d not in rows for d in days):
        raise ValueError("Incomplete seven-day window")
    value = rows[latest]
    mean = (sum((rows[d][2] for d in days), Decimal(0))/7).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)
    result = {
        "schema_version": "context_pulse_v1",
        "signal_id": "global_daily_temperature_anomaly",
        "scope": "global", "unit": "°C", "baseline": "1991–2020",
        "affects_index": False, "source": SOURCE, "source_url": URL,
        "source_updated_on": release.isoformat(), "observed_on": latest.isoformat(),
        "retrieved_at": checked.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z"),
        "producer_status": value[3].lower(),
        "value": float(value[2]), "temperature": float(value[0]), "reference_temperature": float(value[1]),
        "mean_7d": float(mean), "mean_7d_status": "preliminary" if any(rows[d][3] == "PRELIMINARY" for d in days) else "final",
        "window": [{"date": d.isoformat(), "anomaly": float(rows[d][2]), "status": rows[d][3].lower()} for d in days],
        "provenance": "verified_source_excerpt" if excerpt else "direct_source_fetch",
        "source_bytes_sha256": hashlib.sha256(raw).hexdigest(),
        "source_hash_scope": "excerpt" if excerpt else "full_csv",
        "max_age_days": 7,
    }
    return result


def atomic_write(path, data):
    path = Path(path)
    if path.name != "pulse-latest.json":
        raise ValueError("Only pulse-latest.json may be written")
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)+"\n", encoding="utf-8")
    os.replace(tmp, path)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    with urlopen(Request(URL, headers={"User-Agent":"Empresability-Observatory/1.0"}), timeout=25) as response:
        raw = response.read(MAX_BYTES+1)
    if len(raw) > MAX_BYTES:
        raise ValueError("Source exceeds permitted size")
    result = parse(raw, datetime.now(timezone.utc))
    atomic_write(args.output, result)
    print(json.dumps({k:result[k] for k in ("observed_on","source_updated_on","producer_status","value","mean_7d","provenance")}))


if __name__ == "__main__":
    main()
