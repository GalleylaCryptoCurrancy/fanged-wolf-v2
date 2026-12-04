"""Fanged Wolf — executable PoC harnesses.

The judgment layer demands executed proof, not scanner lines. These
two generic harnesses produce that proof for the two most common
fatal classes, against the operator's OWN test accounts on an
in-scope target:

- idor_diff: fetch account A's own object, A's session against B's
  object, and B's session against B's object. If A's session reads
  B's object AND the body carries B's private marker, the cross-read
  is proven — three requests total, no more.
- race_fire: fire N identical state-changing requests concurrently
  (hard cap 20) and count how many succeed with the success marker.
  More successes than the action should allow proves the race.

Both harnesses refuse out-of-scope targets before sending anything,
write a JSON evidence file, and return a summary dict. They are
deliberately small: a harness the operator has not read is a harness
that does not run.
"""
from __future__ import annotations

import json
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .scope import Scope

RACE_CAP = 20


def _fetch(url: str, headers: dict, method: str = "GET", data: bytes | None = None,
           timeout: int = 20) -> tuple[int, str]:
    req = urllib.request.Request(url, headers=headers, method=method, data=data)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:
        return 0, f"{type(e).__name__}: {e}"


def _save(evidence_dir: Path, kind: str, payload: dict) -> str:
    evidence_dir.mkdir(parents=True, exist_ok=True)
    path = evidence_dir / f"poc-{kind}-{int(time.time())}.json"
    path.write_text(json.dumps(payload, indent=1), encoding="utf-8")
    return str(path)


def idor_diff(spec: dict, scope: Scope, evidence_dir: Path) -> dict:
    """spec: {url_template (with {id}), marker,
              account_a: {headers, own_id}, account_b: {headers, own_id}}"""
    template = spec["url_template"]
    scope.require(template.replace("{id}", "1"))  # refuse out-of-scope first
    a, b = spec["account_a"], spec["account_b"]
    marker = spec.get("marker", "")
    a_own = _fetch(template.replace("{id}", str(a["own_id"])), a.get("headers", {}))
    a_other = _fetch(template.replace("{id}", str(b["own_id"])), a.get("headers", {}))
    b_other = _fetch(template.replace("{id}", str(b["own_id"])), b.get("headers", {}))
    cross_read = (a_other[0] == 200 and bool(marker) and marker in a_other[1]
                  and marker not in a_own[1])
    result = {"harness": "idor_diff", "target": template,
              "a_own_status": a_own[0], "a_other_status": a_other[0],
              "b_other_status": b_other[0], "marker": marker,
              "cross_read_proven": cross_read,
              "a_other_excerpt": a_other[1][:300],
              "verdict": ("PROVEN: A's session read B's object incl. B's private marker"
                          if cross_read else
                          "not proven: cross-read blocked or marker absent — kill or rethink")}
    result["evidence"] = _save(evidence_dir, "idor", result)
    return result


def race_fire(spec: dict, scope: Scope, evidence_dir: Path) -> dict:
    """spec: {url, method, headers, data (str), parallel, success_marker}"""
    url = spec["url"]
    scope.require(url)
    n = max(2, min(int(spec.get("parallel", 10)), RACE_CAP))
    headers = spec.get("headers", {})
    method = spec.get("method", "POST")
    data = spec.get("data", "").encode() if spec.get("data") else None
    marker = spec.get("success_marker", "")

    def one(_i: int) -> tuple[int, str]:
        return _fetch(url, headers, method=method, data=data, timeout=30)

    with ThreadPoolExecutor(max_workers=n) as pool:
        results = list(pool.map(one, range(n)))
    successes = sum(1 for st, body in results if st == 200 and (not marker or marker in body))
    result = {"harness": "race_fire", "target": url, "parallel": n,
              "statuses": [st for st, _ in results], "successes": successes,
              "verdict": (f"PROVEN: {successes} of {n} parallel requests succeeded — "
                          "the action is not atomic" if successes > 1 else
                          "not proven: at most one success — the action held")}
    result["evidence"] = _save(evidence_dir, "race", result)
    return result
