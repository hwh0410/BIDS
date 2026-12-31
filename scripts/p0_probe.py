"""P0 read-only source smoke check, not an ETL pipeline or production readiness test."""
import argparse
import hashlib
import json
import math
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

TP = "https://service.taipower.com.tw/data/opendata/apply/file/"
WEATHER_FIELDS = {
    "temperature_2m": "°C",
    "wind_speed_10m": "m/s",
    "wind_speed_100m": "m/s",
    "shortwave_radiation": "W/m²",
}
URLS = {
    "tp-generation": TP + "d006001/001.json",
    "tp-load": TP + "d006020/001.json",
    "tp-history": TP + "d006010/001.json",
    "om-forecast": "https://api.open-meteo.com/v1/forecast?" + urlencode({
        "latitude": 23.5, "longitude": 120.5, "hourly": ",".join(WEATHER_FIELDS),
        "wind_speed_unit": "ms", "timezone": "GMT", "forecast_days": 2,
    }),
}
TAIWAN = timezone(timedelta(hours=8))
NUMBER = re.compile(r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:\([+-]?\d+(?:\.\d+)?%\))?$")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def numeric(value, *, missing=False):
    if missing and (value is None or str(value).strip() in ("", "-")):
        return None
    require(not isinstance(value, bool), "boolean is not a number")
    raw = str(value).strip()
    require(NUMBER.fullmatch(raw), "invalid numeric field")
    number = float(raw.split("(")[0])
    require(math.isfinite(number), "non-finite number")
    return number


def iso_time(value):
    require(isinstance(value, str) and "T" in value, "expected ISO datetime")
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def generation(payload):
    require(isinstance(payload, dict), "expected object")
    ts = iso_time(payload.get("DateTime"))
    rows = payload.get("aaData")
    require(isinstance(rows, list) and rows, "empty/missing aaData")
    fields = {"機組類型", "機組名稱", "裝置容量(MW)", "淨發電量(MW)"}
    totals = {}
    details = 0
    missing_capacity = 0
    for row in rows:
        require(isinstance(row, dict) and fields <= row.keys(), "unexpected generation row")
        require(isinstance(row["機組類型"], str) and isinstance(row["機組名稱"], str),
                "invalid generation classification")
        if row["機組類型"] not in ("太陽能", "風力"):
            continue
        cap = numeric(row["裝置容量(MW)"], missing=True)
        power = numeric(row["淨發電量(MW)"], missing=True)
        if row["機組名稱"].startswith("小計"):
            require(row["機組類型"] not in totals, "duplicate technology subtotal")
            require(cap is not None and cap > 0 and power is not None and power >= 0,
                    "invalid technology subtotal")
            totals[row["機組類型"]] = {"generation_mw": power, "capacity_mw": cap}
        else:
            details += 1
            missing_capacity += cap is None
    require(set(totals) == {"太陽能", "風力"}, "missing wind/solar subtotal")
    # A naive DateTime is reported verbatim; +08:00 is only a provisional interpretation.
    local = ts.replace(tzinfo=TAIWAN) if ts.tzinfo is None else ts.astimezone(TAIWAN)
    return {
        "timestamp_raw": payload["DateTime"],
        "timestamp_utc_if_taipei": local.astimezone(timezone.utc).isoformat(),
        "timezone_explicit": ts.tzinfo is not None,
        "rows": len(rows), "wind_solar_detail_rows": details,
        "detail_rows_missing_capacity": missing_capacity,
        "reported_subtotals": totals, "aggregation": "provider subtotal only; no double counting",
    }


def load(payload):
    require(isinstance(payload, dict), "expected object")
    require(payload.get("success") is True or payload.get("success") == "true", "provider did not report success")
    rows = payload.get("records")
    require(isinstance(rows, list) and rows and all(isinstance(r, dict) for r in rows),
            "missing/malformed records")
    matches = [r["curr_load"] for r in rows if "curr_load" in r]
    publish = [r["publish_time"] for r in rows if "publish_time" in r]
    require(len(matches) == len(publish) == 1, "expected one load and publication field")
    require(isinstance(publish[0], str) and publish[0], "invalid publication field")
    value = numeric(matches[0])
    require(value >= 0, "negative system load")
    return {
        "rows": len(rows), "curr_load_raw": value, "unit": "pending source unit verification",
        "publish_time_raw": publish[0], "measurement_time": None,
        "join_ready": False,
    }


def history(payload):
    # Catalog documents field names, not JSON wrapping or timestamp format. Fail closed.
    rows = payload if isinstance(payload, list) else None
    if isinstance(payload, dict):
        candidates = [payload[k] for k in ("aaData", "data", "records")
                      if isinstance(payload.get(k), list)]
        if len(candidates) == 1:
            rows = candidates[0]
    require(isinstance(rows, list) and rows, "unverified historical envelope; inspect source manually")
    fields = {"FUEL_TYPE", "UNIT_NAME", "DATETIME", "NET_P"}
    dates, keys = [], set()
    duplicates = missing = 0
    for row in rows:
        require(isinstance(row, dict) and fields <= row.keys(), "unexpected historical row")
        require(isinstance(row["FUEL_TYPE"], str) and isinstance(row["UNIT_NAME"], str),
                "invalid history classification")
        raw = row["DATETIME"]
        require(isinstance(raw, str) and raw.strip(), "missing historical timestamp")
        dates.append(raw)
        key = (row["FUEL_TYPE"], row["UNIT_NAME"], raw)
        duplicates += key in keys
        keys.add(key)
        missing += numeric(row["NET_P"], missing=True) is None
    return {
        "rows": len(rows), "timestamp_raw_lexical_min": min(dates),
        "timestamp_raw_lexical_max": max(dates), "duplicate_keys": duplicates,
        "missing_net_p": missing, "unit_and_timezone_verified": False, "join_ready": False,
        "warning": "lexical range only; confirm timestamp format, NET_P unit and coverage",
    }


def weather(payload):
    require(isinstance(payload, dict) and not payload.get("error"), "weather API error")
    require(payload.get("utc_offset_seconds") == 0, "expected GMT/UTC response")
    hourly, units = payload.get("hourly"), payload.get("hourly_units")
    require(isinstance(hourly, dict) and isinstance(units, dict), "missing hourly data or units")
    times = hourly.get("time")
    require(isinstance(times, list) and len(times) >= 2, "missing hourly time series")
    parsed = [iso_time(t) for t in times]
    require(all(t.tzinfo is None or t.utcoffset() == timedelta(0) for t in parsed),
            "non-UTC timestamp")
    parsed = [t.replace(tzinfo=timezone.utc) for t in parsed]
    require(all(b - a == timedelta(hours=1) for a, b in zip(parsed, parsed[1:])),
            "unexpected time interval or duplicate")
    missing = {}
    for name, unit in WEATHER_FIELDS.items():
        require(units.get(name) == unit, f"unexpected unit: {name}")
        values = hourly.get(name)
        require(isinstance(values, list) and len(values) == len(times), f"length mismatch: {name}")
        missing[name] = sum(numeric(v, missing=True) is None for v in values)
        require(missing[name] < len(times), f"all values missing: {name}")
    return {
        "hours": len(times), "first_valid_utc": parsed[0].isoformat(),
        "last_valid_utc": parsed[-1].isoformat(), "units": WEATHER_FIELDS,
        "missing": missing, "payload_kind": "forecast-shaped", "run_initialization_utc": None,
        "backtest_ready": False,
    }


PARSERS = {"tp-generation": generation, "tp-load": load, "tp-history": history,
           "om-forecast": weather}


def inspect(source, content):
    payload = json.loads(content.decode("utf-8-sig"))
    return PARSERS[source](payload)


def read_limit(stream, max_bytes):
    content = stream.read(max_bytes + 1)
    require(len(content) <= max_bytes, "payload exceeds configured size limit")
    return content


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", choices=URLS)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--input", type=Path, help="local JSON (excerpt or simulated fixture)")
    mode.add_argument("--live", action="store_true", help="one public GET, no credentials")
    p.add_argument("--input-kind", choices=("public_excerpt", "simulated", "unverified"),
                   default="unverified", help="provenance label for local inputs; not verified by script")
    p.add_argument("--allow-noncommercial", action="store_true",
                   help="confirm free Open-Meteo API is only used non-commercially")
    p.add_argument("--max-mib", type=int, default=8, help="bounded payload (1–256 MiB)")
    args = p.parse_args(argv)
    if not 1 <= args.max_mib <= 256:
        p.error("--max-mib must be 1 to 256")
    if args.live and args.input_kind != "unverified":
        p.error("--input-kind is only for local inputs")
    if args.live and args.source == "om-forecast" and not args.allow_noncommercial:
        p.error("free Open-Meteo usage requires explicit non-commercial confirmation")
    result = {"source": args.source, "source_url": URLS[args.source],
              "mode": "live" if args.live else "local_input",
              "input_kind": "live_response" if args.live else args.input_kind,
              "checked_at_utc": datetime.now(timezone.utc).isoformat()}
    limit = args.max_mib * 1024 * 1024
    try:
        if args.live:
            with urlopen(Request(URLS[args.source], headers={
                "User-Agent": "BIDS-P0-read-only/0.1", "Accept": "application/json"
            }), timeout=30) as response:
                result["http_status"] = response.status
                require(response.status == 200, "unexpected HTTP status")
                content = read_limit(response, limit)
        else:
            with args.input.open("rb") as stream:
                content = read_limit(stream, limit)
        result.update(bytes=len(content), sha256=hashlib.sha256(content).hexdigest())
        result.update(summary=inspect(args.source, content), status="shape_ok")
        code = 0
    except HTTPError as exc:
        result.update(status="failed", error=f"HTTP {exc.code}")
        code = 1
    except (URLError, OSError, ValueError, TypeError, KeyError) as exc:
        result.update(status="failed", error=str(exc))
        code = 1
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    return code


if __name__ == "__main__":
    sys.exit(main())
