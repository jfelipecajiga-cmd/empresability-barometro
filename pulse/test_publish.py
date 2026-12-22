"""Local disposable bare-repository tests; never accesses a real remote."""
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from publish import valid_payload, prevent_regression, publish, DEST
from refresh import parse

NOW = datetime(2026,12,22,20,0,tzinfo=timezone.utc)
EXCERPT = Path(__file__).with_name("source-excerpt-2026-12-22.csv").read_bytes()

def fixture():
    d = parse(EXCERPT, NOW, excerpt=True)
    # Synthetic direct-transport metadata ONLY for a disposable local test.
    d.update(provenance="direct_source_fetch", source_hash_scope="full_csv")
    return d

def g(path, *args):
    return subprocess.check_output(["git","-C",str(path),*args],text=True,stderr=subprocess.DEVNULL).strip()

class Publishing(unittest.TestCase):
    def test_reject_manual_preview(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t)/"pulse-latest.json"
            p.write_text(json.dumps(parse(EXCERPT,NOW,excerpt=True)))
            with self.assertRaises(ValueError):
                valid_payload(p,NOW)
    def test_reject_regression(self):
        base = fixture()
        with self.assertRaises(ValueError):
            prevent_regression(base,{**base, "observed_on":"2026-12-19"})
        with self.assertRaises(ValueError):
            prevent_regression({**base,"producer_status":"final"},base)
    def test_isolated_branch_and_last_valid(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)
            bare=root/"remote"
            repo=root/"work"
            repo.mkdir(); bare.mkdir()
            g(bare,"init","--bare")
            g(repo,"init","-b","main")
            (repo/"barometer-latest.json").write_text("unchanged")
            g(repo,"add","barometer-latest.json")
            g(repo,"-c","user.name=Test","-c","user.email=test@example.org","commit","-m","main")
            g(repo,"remote","add","origin",str(bare))
            g(repo,"push","origin","main")
            before=g(bare,"rev-parse","refs/heads/main")
            signal=root/"pulse-latest.json"; signal.write_text(json.dumps(fixture()))
            sha=publish(signal,repo,now=NOW)
            self.assertEqual(g(bare,"rev-parse",DEST),sha)
            self.assertEqual(set(g(bare,"ls-tree","--name-only",DEST).splitlines()),{"pulse-latest.json","README.md"})
            self.assertEqual(g(bare,"rev-parse","refs/heads/main"),before)
            self.assertEqual((repo/"barometer-latest.json").read_text(),"unchanged")
            self.assertEqual(publish(signal,repo,now=NOW),"unchanged")
            signal.write_text(json.dumps({**fixture(),"observed_on":"2026-12-19"}))
            with self.assertRaises(ValueError): publish(signal,repo,now=NOW)
            self.assertEqual(g(bare,"rev-parse",DEST),sha)
            self.assertEqual(g(bare,"rev-parse","refs/heads/main"),before)

if __name__=="__main__": unittest.main()
