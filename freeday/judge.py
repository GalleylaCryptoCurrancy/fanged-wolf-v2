"""Fanged Wolf — the judgment layer (the part that decides wins/losses).

Lone Wolf gave the workbench hands and a ranking brain. This module
codifies the discipline that actually decides outcomes, learned from
real batches (Aave V4 0/8, Polymesh 12x not-eligible):

1. Candidates are structured objects — hypothesis, fatal loss class,
   prerequisites — not scanner lines.
2. THE DOCS CHECK (Aturan Ketelitian): before any "missing check /
   design" claim is filed, the protocol's own docs, tests and prior
   audits are grepped for the EXACT behaviour. If a source documents
   it as intended, the candidate is KILLED — a PoC proving intended
   behaviour proves nothing.
3. THE KILL-CHECKS: upstream parity, manual-recovery path, control
   semantics ("does the loss happen inside the territory this control
   promises to guard, per its own definition?"), duplicate risk.
   Every check must be answered WITH evidence before filing.
4. THE STRICT FILING GATE: verified finding + executed PoC evidence
   + clean docs check + all kill-checks answered + honest severity +
   a fix suggestion. Anything missing, the candidate does not file.
5. THE JUDGE: an LLM applies these same house rules to the candidate
   record and advises file / kill / needs-poc / needs-docs. Advisory
   only — the human decides; the gate enforces the evidence either way.
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path

LOSS_CLASSES = ["pooled-drain", "other-users-money", "mass-takeover",
                "unlimited-spend", "credit-without-payment", "logic"]

KILL_CHECKS: dict[str, str] = {
    "docs-semantics": "Read the control's DEFINITION (docs page), not just its mechanics: "
                      "is this behaviour documented as intended there?",
    "upstream-parity": "Is the behaviour identical to the upstream library/protocol "
                       "with no protocol-specific path? (Parity = out of scope.)",
    "manual-recovery": "Can the user/issuer fix it themselves through ordinary use "
                       "(revoke, re-add, re-create)? If yes, it is almost surely known behaviour.",
    "control-scope": "Does the loss happen INSIDE the territory the control promises "
                     "to guard, per its documented definition?",
    "dup-risk": "Is this an obvious/popular surface? Private duplicates are invisible — "
                "note the risk honestly instead of assuming first.",
}

INTENDED_MARKERS = ["intended", "by design", "expected behaviour", "expected behavior",
                    "known behaviour", "known behavior", "known issue", "will not fix",
                    "wontfix", "acknowledged", "not a bug", "working as intended"]


class CandidateBook:
    """Candidates live in one JSON file next to the workbench data."""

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

    def add(self, finding_id: int, title: str, loss_class: str, hypothesis: str,
            prerequisites: str = "", fix: str = "") -> dict:
        if loss_class not in LOSS_CLASSES:
            raise ValueError(f"loss_class must be one of {LOSS_CLASSES}")
        cand = {"id": len(self.rows) + 1, "finding_id": finding_id, "title": title,
                "loss_class": loss_class, "hypothesis": hypothesis,
                "prerequisites": prerequisites, "fix": fix,
                "docs_check": None, "kill_checks": {}, "poc_evidence": "",
                "judge_notes": [], "created": time.time()}
        self.rows.append(cand)
        self.save()
        return cand

    def get(self, cand_id: int) -> dict:
        for c in self.rows:
            if c["id"] == cand_id:
                return c
        raise KeyError(f"no candidate {cand_id}")


def docs_check(book: CandidateBook, cand_id: int, source_dirs: list[Path],
               terms: list[str]) -> dict:
    """Grep the protocol's own sources for the candidate's behaviour.

    Returns matches plus the subset whose lines carry intended-design
    markers. Any intended hit flips the suggestion to KILL — that is
    the Aave/Polymesh rule, enforced by the filing gate.
    """
    matches: list[dict] = []
    intended: list[dict] = []
    pats = [re.compile(re.escape(t), re.I) for t in terms if t.strip()]
    for base in source_dirs:
        if not base.exists():
            continue
        for path in sorted(base.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in (
                    ".md", ".txt", ".sol", ".rs", ".py", ".ts", ".js", ".json"):
                continue
            try:
                lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
            except OSError:
                continue
            for i, ln in enumerate(lines, 1):
                if any(p.search(ln) for p in pats):
                    rec = {"file": str(path), "line": i, "text": ln.strip()[:200]}
                    matches.append(rec)
                    low = ln.lower()
                    if any(m in low for m in INTENDED_MARKERS):
                        intended.append(rec)
    result = {"terms": terms, "matches": matches[:50], "intended_hits": intended[:20],
              "suggestion": ("KILL — the behaviour is documented as intended design"
                             if intended else
                             "no intended-design documentation found — proceed, "
                             "and keep the kill-checks honest")}
    cand = book.get(cand_id)
    cand["docs_check"] = result
    book.save()
    return result


def set_kill_check(book: CandidateBook, cand_id: int, check: str,
                   answer: str, evidence: str) -> dict:
    if check not in KILL_CHECKS:
        raise ValueError(f"check must be one of {sorted(KILL_CHECKS)}")
    cand = book.get(cand_id)
    cand["kill_checks"][check] = {"answer": answer, "evidence": evidence}
    book.save()
    return cand


def set_poc(book: CandidateBook, cand_id: int, evidence_ref: str) -> dict:
    cand = book.get(cand_id)
    cand["poc_evidence"] = evidence_ref
    book.save()
    return cand


def filing_gate(cand: dict, finding_status: str) -> tuple[bool, list[str]]:
    """The strict gate. Returns (fileable, missing) — every item is a
    house rule with a batch loss behind it."""
    missing: list[str] = []
    if finding_status != "verified":
        missing.append(f"finding is '{finding_status}', not verified by a human PoC review")
    if len(cand.get("hypothesis", "")) < 40:
        missing.append("hypothesis too thin — state the mechanism and the loss precisely")
    if not cand.get("poc_evidence"):
        missing.append("no executed-PoC evidence attached (poc-set)")
    dc = cand.get("docs_check")
    if not dc:
        missing.append("docs check not run (docs-check) — Aturan Ketelitian")
    elif dc.get("intended_hits"):
        missing.append("docs check found INTENDED-DESIGN documentation — KILL, do not file")
    for check in KILL_CHECKS:
        rec = cand.get("kill_checks", {}).get(check)
        if not rec or len(rec.get("answer", "")) < 10 or len(rec.get("evidence", "")) < 10:
            missing.append(f"kill-check '{check}' unanswered or evidence-free")
    if len(cand.get("fix", "")) < 20:
        missing.append("no real fix suggestion — the receiving team must be satisfied")
    return (not missing), missing


JUDGE_RULES = """You are the triage judge for a bug-bounty workbench, applying these house rules strictly:
- Fatal-first: only large-loss classes matter (pooled drains, other users' money, mass takeover, unlimited spend, credit without payment).
- If the protocol's docs/tests/audits document the behaviour as intended, the verdict is KILL — a PoC of intended behaviour proves nothing.
- Identical-to-upstream behaviour with no protocol-specific path is out of scope: KILL.
- If the user/issuer can fix it through ordinary use, it is known behaviour: KILL unless the recovery path itself is broken.
- The loss must sit inside the territory the control's own definition promises to guard.
- No executed PoC evidence: NEEDS-POC. No docs check: NEEDS-DOCS.
Reply with ONLY a JSON object: {"verdict": "file"|"kill"|"needs-poc"|"needs-docs", "why": "<two short sentences max>"}"""


def judge_advise(book: CandidateBook, cand_id: int, model: str | None = None,
                 transport=None) -> dict:
    """LLM judge over the candidate record. Advisory; recorded."""
    from .advisor import DEFAULT_MODEL, _ask, default_transport, free_models, parse_verdict
    cand = book.get(cand_id)
    dc = cand.get("docs_check") or {}
    brief = (
        f"TITLE: {cand['title']}\nLOSS CLASS: {cand['loss_class']}\n"
        f"HYPOTHESIS: {cand['hypothesis']}\nPREREQUISITES: {cand['prerequisites']}\n"
        f"POC EVIDENCE: {cand['poc_evidence'] or 'NONE'}\n"
        f"DOCS CHECK: {dc.get('suggestion', 'not run')} "
        f"(matches {len(dc.get('matches', []))}, intended hits {len(dc.get('intended_hits', []))})\n"
        f"KILL CHECKS ANSWERED: {sorted(cand.get('kill_checks', {})) or 'none'}\n")
    prompt = JUDGE_RULES + "\n\nCANDIDATE:\n" + brief
    send = transport or default_transport()
    model = model or DEFAULT_MODEL
    candidates = [model] + [m for m in free_models(send) if m != model]
    last = None
    for cand_model in candidates[:3]:
        try:
            verdict = _ask(send, cand_model, prompt, prompt, parse_verdict)
            verdict["model"] = cand_model
            cand.setdefault("judge_notes", []).append(verdict)
            book.save()
            return verdict
        except Exception as e:  # AdvisorUnavailable or transport failure
            last = e
    raise RuntimeError(f"judge unavailable: {last}")
