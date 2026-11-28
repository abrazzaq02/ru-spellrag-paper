"""Shared bootstrap for scripts: puts src/ on the path, loads config, logs run metadata."""
import sys, pathlib, json, argparse
import os
CODE = pathlib.Path(__file__).resolve().parents[1]
ROOT = pathlib.Path(os.environ.get("RSR_ROOT", CODE)).resolve()   # data/outputs root (tests use a temp dir)
sys.path.insert(0, str(CODE / "src"))
from rsr.io_utils import load_config, p, sha256_file, now_utc, write_json  # noqa: E402

CFG = load_config(ROOT / "config" / "config.yaml" if (ROOT / "config" / "config.yaml").exists() else CODE / "config" / "config.yaml")


def P(key):
    return ROOT / CFG["paths"][key]


def log_run(outdir, script, args, extra=None):
    meta = {"script": script, "time_utc": now_utc(), "args": vars(args) if args else {},
            "config_sha256": sha256_file(CODE / "config" / "config.yaml"), **(extra or {})}
    write_json(meta, pathlib.Path(outdir) / f"run_meta_{pathlib.Path(script).stem}.json")
    return meta


def require(*paths):
    missing = [str(x) for x in paths if not pathlib.Path(x).exists()]
    if missing:
        sys.exit("MISSING required input(s):\n  " + "\n  ".join(missing) +
                 "\nSee DATA_MANIFEST.md for where each file comes from.")
