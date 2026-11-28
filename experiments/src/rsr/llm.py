"""Groq LLM client with a contamination-safe cache and per-call cost/latency logging.

Cache design (replaces the original run_cached, which keyed only by query_id):
  * one JSONL file per (experiment, system, run_id): outputs/generation/<exp>/<system>_run<k>.jsonl
  * each record's `key` = sha256(model | params | run_id | prompt). A cached output is reused ONLY
    if the key matches exactly, i.e. same model, params, run and the exact same prompt text
    (which contains the retrieved context). A changed context => new key => new call.
  * ERROR outputs are never reused.
  * old caches from the original Drive folder are NEVER read by this module.
The API key is read from the environment variable GROQ_API_KEY and is never printed or logged.
"""
from __future__ import annotations
import json, os, pathlib, time
from .io_utils import sha256_text, now_utc


class JsonlCache:
    def __init__(self, path):
        self.path = pathlib.Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.rec = {}
        if self.path.exists():
            for line in open(self.path, encoding="utf-8"):
                if line.strip():
                    r = json.loads(line)
                    if r.get("output") != "ERROR":
                        self.rec[r["key"]] = r

    def get(self, key):
        return self.rec.get(key)

    def put(self, record):
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        if record.get("output") != "ERROR":
            self.rec[record["key"]] = record


class GroqLLM:
    def __init__(self, model, temperature=0, max_tokens=800, reasoning_effort="low",
                 pause_s=3.0, max_retries=6):
        key = os.environ.get("GROQ_API_KEY")
        if not key:
            raise RuntimeError("GROQ_API_KEY is not set (in Colab: Secrets -> GROQ_API_KEY).")
        from groq import Groq
        self.client = Groq(api_key=key)
        self.model, self.pause_s, self.max_retries = model, pause_s, max_retries
        self.params = {"temperature": temperature, "max_tokens": max_tokens,
                       "reasoning_effort": reasoning_effort}

    def cache_key(self, prompt, run_id):
        return sha256_text(json.dumps({"model": self.model, "params": self.params,
                                       "run_id": run_id, "prompt": prompt}, sort_keys=True))

    def call(self, prompt):
        """Returns dict(output, latency_s, usage, model_returned, request_id, attempts, error).
        latency_s measures the API call only (not the rate-limit pause or retry waits)."""
        last_err = None
        for attempt in range(1, self.max_retries + 1):
            try:
                t = time.perf_counter()
                r = self.client.chat.completions.create(
                    model=self.model, messages=[{"role": "user", "content": prompt}], **self.params)
                lat = time.perf_counter() - t
                u = getattr(r, "usage", None)
                usage = {}
                for f in ("prompt_tokens", "completion_tokens", "total_tokens", "queue_time",
                          "prompt_time", "completion_time", "total_time"):
                    v = getattr(u, f, None) if u is not None else None
                    if v is not None:
                        usage[f] = v
                time.sleep(self.pause_s)
                return {"output": (r.choices[0].message.content or "").strip(), "latency_s": lat,
                        "usage": usage, "model_returned": getattr(r, "model", None),
                        "request_id": getattr(r, "id", None), "attempts": attempt, "error": None}
            except Exception as e:
                status = getattr(e, "status_code", None)
                last_err = f"{type(e).__name__}({status})"
                if status in (400, 401, 403, 404):
                    raise
                wait = 20 * attempt
                try:  # honour Retry-After when the API sends it
                    wait = max(wait, float(e.response.headers.get("retry-after")))
                except Exception:
                    pass
                print(f"  API error {last_err}; waiting {wait:.0f}s (attempt {attempt})")
                time.sleep(wait)
        return {"output": "ERROR", "latency_s": None, "usage": {}, "model_returned": None,
                "request_id": None, "attempts": self.max_retries, "error": last_err}


def run_items(llm, cache, items, run_id, meta, progress_every=10):
    """items: list of dicts with keys query_id, prompt, context_ids. Returns list of records."""
    out, new = [], 0
    for n, it in enumerate(items, 1):
        key = llm.cache_key(it["prompt"], run_id)
        rec = cache.get(key)
        if rec is None:
            res = llm.call(it["prompt"])
            rec = {"key": key, "query_id": it["query_id"], "run_id": run_id,
                   "prompt_sha256": sha256_text(it["prompt"]), "context_ids": it.get("context_ids"),
                   "model": llm.model, "params": llm.params, "time_utc": now_utc(), **meta, **res}
            cache.put(rec)
            new += 1
            if new % progress_every == 0:
                print(f"  {n}/{len(items)} {it['query_id']}: {str(rec['output'])[:60]!r}")
        out.append(rec)
    print(f"done: {len(items)} items, {new} new API calls, {len(items) - new} reused from this run's cache")
    return out
