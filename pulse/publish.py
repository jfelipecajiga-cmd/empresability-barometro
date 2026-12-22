"""Publish a validated context signal to an independent data-only branch.
Never change or push main. A failure leaves the previous remote cut untouched.
"""
import argparse
from datetime import date, datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import tempfile
from refresh import URL

DEST = "refs/heads/pulse-data"
ALLOWED_FILES = {"pulse-latest.json", "README.md"}
README = """# Pulso Vivo — datos de contexto
Este feed independiente no influye en el índice del Barómetro Empresability.
Contiene información modificada del Copernicus Climate Change Service (C3S);
la Comisión Europea y ECMWF no son responsables de su utilización.
Serie primaria: https://sites.ecmwf.int/data/climatepulse/data/series/era5_daily_series_2t_global.csv
Licencia: https://ewds.climate.copernicus.eu/licences/licence-to-use-copernicus-products
La observación, la actualización de la fuente y la verificación tienen fechas distintas.
"""


def git(path, *args, check=True):
    return subprocess.run(["git", "-C", str(path), *args], text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=check)


def valid_payload(path, now, *, fresh=True):
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    if (d.get("schema_version") != "context_pulse_v1"
            or d.get("signal_id") != "global_daily_temperature_anomaly"
            or d.get("scope") != "global" or d.get("unit") != "°C"
            or d.get("baseline") != "1991–2020"
            or d.get("affects_index") is not False
            or d.get("provenance") != "direct_source_fetch"
            or d.get("source_hash_scope") != "full_csv"
            or not re.fullmatch(r"[0-9a-f]{64}", str(d.get("source_bytes_sha256")))
            or d.get("source_url") != URL
            or d.get("producer_status") not in {"preliminary", "final"}):
        raise ValueError("Source contract validation failed")
    observed = date.fromisoformat(d["observed_on"])
    release = date.fromisoformat(d["source_updated_on"])
    checked = datetime.fromisoformat(d["retrieved_at"])
    if checked.tzinfo is None or observed > release or release > now.date() or checked > now:
        raise ValueError("Invalid source dates")
    if fresh and ((now.date()-observed).days > 7 or (now-checked).total_seconds() > 86400):
        raise ValueError("Candidate expired")
    return d


def prevent_regression(previous, candidate):
    if (candidate["observed_on"] < previous["observed_on"]
            or candidate["source_updated_on"] < previous["source_updated_on"]
            or (candidate["observed_on"] == previous["observed_on"]
                and previous["producer_status"] == "final"
                and candidate["producer_status"] != "final")):
        raise ValueError("Rejecting regression of the last verified cut")


def publish(path, repo, *, now=None):
    now = now or datetime.now(timezone.utc)
    path = Path(path).resolve()
    if path.name != "pulse-latest.json":
        raise ValueError("Expected independent pulse-latest.json")
    candidate = valid_payload(path, now)
    repo = Path(repo).resolve()
    before = git(repo, "rev-parse", "HEAD").stdout.strip()
    remote = git(repo, "ls-remote", "--exit-code", "--heads", "origin", DEST, check=False)
    if remote.returncode not in (0, 2):
        raise RuntimeError("Cannot determine remote data branch; no changes")
    exists = remote.returncode == 0
    if exists:
        git(repo, "fetch", "--no-tags", "origin", DEST)
        ref = git(repo, "rev-parse", "FETCH_HEAD").stdout.strip()
    else:
        ref = before
    with tempfile.TemporaryDirectory(prefix="context-pulse-") as tmp:
        worktree = Path(tmp)/"data"
        git(repo, "worktree", "add", "--detach", str(worktree), ref)
        try:
            if exists:
                files = set(git(worktree, "ls-tree", "--name-only", "HEAD").stdout.splitlines())
                if files != ALLOWED_FILES:
                    raise ValueError("Existing data branch has unexpected paths; no changes")
                previous = valid_payload(worktree/"pulse-latest.json", now, fresh=False)
                prevent_regression(previous, candidate)
            else:
                git(worktree, "switch", "--orphan", "pulse-data")
            (worktree/"pulse-latest.json").write_bytes(path.read_bytes())
            (worktree/"README.md").write_text(README, encoding="utf-8")
            git(worktree, "add", "--", "pulse-latest.json", "README.md")
            diff = git(worktree, "diff", "--cached", "--quiet", check=False)
            if diff.returncode == 0:
                return "unchanged"
            if diff.returncode != 1:
                raise RuntimeError("Cannot inspect candidate diff")
            git(worktree, "-c", "user.name=Empresability Pulse Bot",
                "-c", "user.email=actions@users.noreply.github.com", "commit", "-m",
                "data: validated independent climate pulse "+candidate["observed_on"])
            if set(git(worktree, "ls-tree", "--name-only", "HEAD").stdout.splitlines()) != ALLOWED_FILES:
                raise ValueError("Refusing to push a branch with unexpected files")
            git(worktree, "push", "origin", "HEAD:"+DEST)
            return git(worktree, "rev-parse", "HEAD").stdout.strip()
        finally:
            git(repo, "worktree", "remove", "--force", str(worktree))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    args = p.parse_args()
    print("Published independent context data:",publish(args.path, Path.cwd()))


if __name__ == "__main__":
    main()
