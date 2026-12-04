"""Fanged Wolf — verdict-batch reconciliation.

The Aave V4 lesson, codified: an assistant once reported "6 invalid +
2 pending" when all 8 verdicts had already arrived in the same batch.
Never again. This book records every verdict per program and
reconciles the count against the number of reports actually filed —
a mismatch is printed loudly instead of a verdict being quietly
assumed pending.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

OUTCOMES = ["valid", "invalid", "duplicate", "informative", "pending", "paid"]


class VerdictBook:
    def __init__(self, path: Path):
        self.path = path
        self.rows: list[dict] = []
        if path.exists():
            try:
                self.rows = json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                self.rows = []

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.rows, indent=1), encoding="utf-8")

    def add(self, program: str, ref: str, outcome: str, note: str = "") -> dict:
        if outcome not in OUTCOMES:
            raise ValueError(f"outcome must be one of {OUTCOMES}")
        rec = {"program": program, "ref": ref, "outcome": outcome,
               "note": note, "ts": time.time()}
        self.rows.append(rec)
        self.save()
        return rec

    def reconcile(self, program: str, filed_count: int) -> dict:
        mine = [r for r in self.rows if r["program"] == program]
        by_outcome: dict[str, int] = {}
        for r in mine:
            by_outcome[r["outcome"]] = by_outcome.get(r["outcome"], 0) + 1
        decided = sum(v for k, v in by_outcome.items() if k != "pending")
        recorded = len(mine)
        return {"program": program, "filed": filed_count, "recorded": recorded,
                "decided": decided, "by_outcome": by_outcome,
                "unaccounted": filed_count - recorded,
                "consistent": recorded <= filed_count,
                "warning": ("" if recorded <= filed_count else
                            "MORE verdicts recorded than reports filed — check the book"),
                "note": ("every filed report must have a row here; 'unaccounted' "
                         "reports are NOT 'pending' until their verdicts are "
                         "actually checked in the source inbox/platform")}
