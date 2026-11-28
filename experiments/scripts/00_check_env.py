"""Checks Python packages, GPU, API key presence (never prints the key) and network reachability.
Run locally and in Colab. Writes outputs/logs/env_<host>.json"""
import importlib, os, socket, json, platform
from _common import ROOT, write_json
from rsr.io_utils import env_snapshot

LOCAL = ["numpy", "pandas", "scipy", "yaml", "openpyxl", "pdfplumber"]
COLAB = ["torch", "sentence_transformers", "chromadb", "rank_bm25", "groq"]
rep = {"packages": {}}
for m in LOCAL + COLAB:
    try:
        mod = importlib.import_module(m); rep["packages"][m] = getattr(mod, "__version__", "ok")
    except Exception:
        rep["packages"][m] = None
rep["GROQ_API_KEY_set"] = bool(os.environ.get("GROQ_API_KEY"))
def reach(host):
    try:
        socket.create_connection((host, 443), timeout=5).close(); return True
    except Exception:
        return False
rep["reach"] = {h: reach(h) for h in ["api.groq.com", "huggingface.co"]}
rep.update(env_snapshot())
ok_local = all(rep["packages"][m] for m in LOCAL)
ok_colab = all(rep["packages"][m] for m in COLAB) and rep.get("cuda") and rep["GROQ_API_KEY_set"] \
    and all(rep["reach"].values())
print(json.dumps({k: v for k, v in rep.items() if k != "pip_freeze"}, indent=2, default=str))
print("\nLOCAL analysis scripts runnable :", ok_local)
print("COLAB/GPU+API experiments ready :", bool(ok_colab))
write_json(rep, ROOT / "outputs" / "logs" / f"env_{platform.node() or 'host'}.json")
