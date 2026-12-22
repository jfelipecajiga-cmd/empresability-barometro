from datetime import datetime, timezone
from pathlib import Path
import tempfile
import unittest
from refresh import parse, atomic_write

RAW = Path(__file__).with_name("source-excerpt-2026-12-22.csv").read_bytes()
CHECKED = datetime(2026,12,22,16,0,tzinfo=timezone.utc)

class TestPulse(unittest.TestCase):
    def test_verified_excerpt(self):
        r = parse(RAW, CHECKED, excerpt=True)
        self.assertEqual((r["value"], r["mean_7d"]), (.750,.758))
        self.assertEqual(r["observed_on"], "2026-12-20")
        self.assertEqual(r["source_updated_on"], "2026-12-22")
        self.assertEqual(r["producer_status"], "preliminary")
        self.assertEqual(r["mean_7d_status"], "preliminary")
        self.assertFalse(r["affects_index"])
    def test_missing_day(self):
        raw = b"\n".join(x for x in RAW.splitlines() if not x.startswith(b"2026-12-18"))
        with self.assertRaises(ValueError): parse(raw, CHECKED, excerpt=True)
    def test_bad_schema(self):
        with self.assertRaises(ValueError): parse(RAW.replace(b"ano_91-20",b"invalid"), CHECKED, excerpt=True)
    def test_unknown_status(self):
        with self.assertRaises(ValueError): parse(RAW.replace(b"PRELIMINARY",b"UNKNOWN"), CHECKED, excerpt=True)
    def test_stale(self):
        with self.assertRaises(ValueError): parse(RAW, datetime(2027,1,1,tzinfo=timezone.utc), excerpt=True)
    def test_future_update(self):
        with self.assertRaises(ValueError): parse(RAW, datetime(2026,12,21,tzinfo=timezone.utc), excerpt=True)
    def test_nonfinite(self):
        with self.assertRaises(ValueError): parse(RAW.replace(b"0.750",b"NaN"), CHECKED, excerpt=True)
    def test_bad_anomaly(self):
        with self.assertRaises(ValueError): parse(RAW.replace(b"0.750",b"1.000"), CHECKED, excerpt=True)
    def test_duplicate(self):
        with self.assertRaises(ValueError): parse(RAW+RAW.splitlines()[-1]+b"\n", CHECKED, excerpt=True)
    def test_no_excerpt_as_live(self):
        with self.assertRaises(ValueError): parse(RAW,CHECKED)
    def test_guard_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/"barometer-latest.json"
            out.write_text("intact")
            with self.assertRaises(ValueError): atomic_write(out, {})
            self.assertEqual(out.read_text(),"intact")
            target = Path(tmp)/"pulse-latest.json"
            atomic_write(target,parse(RAW,CHECKED,excerpt=True))
            self.assertTrue(target.exists())

if __name__ == "__main__":
    unittest.main()
