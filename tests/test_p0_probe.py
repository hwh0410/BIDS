import copy
import io
import json
from pathlib import Path
import unittest
from scripts import p0_probe as p

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = ROOT / "data" / "sample" / "p0"


def real_excerpt(name):
    return json.loads((SAMPLES / name).read_text(encoding="utf-8"))


def simulated_weather():
    return {"utc_offset_seconds": 0,
            "hourly_units": dict(p.WEATHER_FIELDS),
            "hourly": {"time": ["2025-01-01T00:00", "2025-01-01T01:00"],
                       **{k: [1, 2] for k in p.WEATHER_FIELDS}}}


class ProbeTest(unittest.TestCase):
    def test_real_generation_excerpt(self):
        s = p.inspect("tp-generation", (SAMPLES / "tp-generation-excerpt.json").read_bytes())
        self.assertEqual(s["reported_subtotals"]["太陽能"]["generation_mw"], 5125.0)
        self.assertEqual(s["reported_subtotals"]["風力"]["generation_mw"], 209.8)
        self.assertEqual(s["timestamp_utc_if_taipei"], "2026-12-31T02:20:00+00:00")
        self.assertFalse(s["timezone_explicit"])

    def test_no_double_count_and_missing_capacity(self):
        q = real_excerpt("tp-generation-excerpt.json")
        row = copy.deepcopy(q["aaData"][0])
        row.update({"機組名稱": "SIMULATED", "裝置容量(MW)": "-", "淨發電量(MW)": "5"})
        q["aaData"].append(row)
        s = p.generation(q)
        self.assertEqual(s["reported_subtotals"]["太陽能"]["generation_mw"], 5125.0)
        self.assertEqual(s["detail_rows_missing_capacity"], 1)

    def test_duplicate_subtotal_rejected(self):
        q = real_excerpt("tp-generation-excerpt.json")
        q["aaData"].append(q["aaData"][0])
        with self.assertRaises(ValueError):
            p.generation(q)

    def test_missing_subtotal_rejected(self):
        q = real_excerpt("tp-generation-excerpt.json")
        q["aaData"].pop()
        with self.assertRaises(ValueError):
            p.generation(q)

    def test_real_load_excerpt_no_fake_join(self):
        s = p.inspect("tp-load", (SAMPLES / "tp-load-excerpt.json").read_bytes())
        self.assertEqual(s["curr_load_raw"], 2989.2)
        self.assertIsNone(s["measurement_time"])
        self.assertFalse(s["join_ready"])

    def test_load_provider_failure(self):
        with self.assertRaises(ValueError):
            p.load({"success": "false", "records": []})

    def test_history_simulated_shape_only(self):
        a = {"FUEL_TYPE": "SIMULATED", "UNIT_NAME": "unit", "DATETIME": "2025-01-01T00:00", "NET_P": "-"}
        s = p.history([a, a])
        self.assertEqual(s["duplicate_keys"], 1)
        self.assertEqual(s["missing_net_p"], 2)
        self.assertFalse(s["join_ready"])

    def test_unexpected_history_envelope(self):
        with self.assertRaises(ValueError):
            p.history({"something": []})

    def test_weather_simulated(self):
        s = p.weather(simulated_weather())
        self.assertEqual(s["hours"], 2)
        self.assertFalse(s["backtest_ready"])

    def test_weather_unit_and_length(self):
        for bad_unit in (True, False):
            q = simulated_weather()
            if bad_unit:
                q["hourly_units"]["wind_speed_100m"] = "km/h"
            else:
                q["hourly"]["wind_speed_100m"] = [1]
            with self.assertRaises(ValueError):
                p.weather(q)

    def test_weather_duplicate_timestamp(self):
        q = simulated_weather()
        q["hourly"]["time"][1] = q["hourly"]["time"][0]
        with self.assertRaises(ValueError):
            p.weather(q)

    def test_weather_missing_all(self):
        q = simulated_weather()
        q["hourly"]["shortwave_radiation"] = [None, None]
        with self.assertRaises(ValueError):
            p.weather(q)

    def test_bom_and_http_error_payload(self):
        q = (SAMPLES / "tp-generation-excerpt.json").read_bytes()
        self.assertEqual(p.inspect("tp-generation", b"\xef\xbb\xbf" + q)["rows"], 2)
        with self.assertRaises(ValueError):
            p.inspect("tp-generation", b"<html>HTTP error</html>")

    def test_size_limit(self):
        with self.assertRaises(ValueError):
            p.read_limit(io.BytesIO(b"abcdef"), 5)

    def test_no_nan_or_silent_zero(self):
        self.assertIsNone(p.numeric("-", missing=True))
        for v in ("NaN", "Infinity", True):
            with self.assertRaises(ValueError):
                p.numeric(v)

    def test_noncommercial_gate(self):
        with self.assertRaises(SystemExit) as ctx:
            p.main(["om-forecast", "--live"])
        self.assertEqual(ctx.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
