"""Command line entry.

  lonewolf scan <target> --scope scope.json [--approve-active] [--db path]
                     [--playbook idor,ssrf]     (v0.2 playbooks)
  lonewolf playbooks                            (v0.2: list playbooks)
  lonewolf findings [--db path] [--status lead|verified|killed|filed]
  lonewolf verify <finding-id> | kill <finding-id>     (human PoC decision)
  lonewolf report --scope scope.json [--db path] [--out reports/]
  lonewolf serve [--db path] [--port 8899] [--key TOKEN]
"""
from __future__ import annotations

import argparse
import secrets
from pathlib import Path

from .gate import Gate
from .planner import Runner
from .playbooks import load_playbooks
from .report import generate
from .scope import Scope
from .store import Store

BASE = Path.home() / "workspace" / "fanged-wolf"
DEFAULT_DB = BASE / "data" / "fangedwolf.db"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="fangedwolf", description="Fanged Wolf — bug-bounty workbench with an LLM advisor (built on Freeday The Faunder v0.5)")
    ap.add_argument("--db", default=str(DEFAULT_DB))
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("scan")
    p.add_argument("target")
    p.add_argument("--scope", required=True)
    p.add_argument("--approve-active", action="store_true",
                   help="operator's explicit word: run gated active steps without prompting")
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--playbook", default="",
                   help="comma-separated playbook ids to run after the base pipeline (see: playbooks)")
    p.add_argument("--advise", action="store_true",
                   help="after recon, ask the LLM advisor which playbooks to run (opt-in: sends a recon summary to OpenRouter)")
    p.add_argument("--model", default="",
                   help="advisor model id (default: LONEWOLF_MODEL or a free OpenRouter model)")

    sub.add_parser("playbooks")

    sub.add_parser("prioritize")

    p = sub.add_parser("candidate")
    p.add_argument("action", choices=["add", "list"])
    p.add_argument("--finding", type=int, default=0)
    p.add_argument("--title", default="")
    p.add_argument("--loss-class", default="logic")
    p.add_argument("--hypothesis", default="")
    p.add_argument("--prereq", default="")
    p.add_argument("--fix", default="")

    p = sub.add_parser("docs-check")
    p.add_argument("cand", type=int)
    p.add_argument("--sources", required=True, help="comma-separated dirs (docs/tests/audits)")
    p.add_argument("--terms", required=True, help="comma-separated behaviour terms to grep")

    p = sub.add_parser("kill-check")
    p.add_argument("cand", type=int)
    p.add_argument("--check", required=True)
    p.add_argument("--answer", required=True)
    p.add_argument("--evidence", required=True)

    p = sub.add_parser("poc-set")
    p.add_argument("cand", type=int)
    p.add_argument("--evidence", required=True)

    p = sub.add_parser("judge")
    p.add_argument("cand", type=int)
    p.add_argument("--model", default="")

    p = sub.add_parser("fileable")
    p.add_argument("cand", type=int)

    p = sub.add_parser("poc-idor")
    p.add_argument("--spec", required=True)
    p.add_argument("--scope", required=True)

    p = sub.add_parser("poc-race")
    p.add_argument("--spec", required=True)
    p.add_argument("--scope", required=True)

    p = sub.add_parser("verdict")
    p.add_argument("action", choices=["add", "reconcile"])
    p.add_argument("--program", required=True)
    p.add_argument("--ref", default="")
    p.add_argument("--outcome", default="pending")
    p.add_argument("--note", default="")
    p.add_argument("--filed", type=int, default=0)

    p = sub.add_parser("auto")
    p.add_argument("target")
    p.add_argument("--scope", required=True)
    p.add_argument("--approve-active", action="store_true",
                   help="operator's explicit word: gated active steps run without prompting")
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--max-rounds", type=int, default=3,
                   help="advisor rounds after the base pipeline (hard cap 6)")
    p.add_argument("--model", default="")

    p = sub.add_parser("advise")
    p.add_argument("target", help="target the stored recon belongs to")
    p.add_argument("--model", default="",
                   help="advisor model id (default: LONEWOLF_MODEL or a free OpenRouter model)")

    p = sub.add_parser("findings")
    p.add_argument("--status")

    p = sub.add_parser("verify"); p.add_argument("id", type=int)
    p = sub.add_parser("kill"); p.add_argument("id", type=int)

    p = sub.add_parser("report")
    p.add_argument("--scope", required=True)
    p.add_argument("--out", default=str(BASE / "reports"))
    p.add_argument("--platform", default="generic",
                   choices=["generic", "bugcrowd", "sherlock", "hackerone"])

    sub.add_parser("triage")

    p = sub.add_parser("contract")
    p.add_argument("path", help="directory of Solidity sources (local static scan, no network)")
    p.add_argument("--program", default="contract-scan")

    p = sub.add_parser("forge")
    p.add_argument("path", help="directory of Solidity sources (scan + scaffold Foundry PoC harnesses)")
    p.add_argument("--out", default="", help="harness output dir (default: data/forge-harness)")
    p.add_argument("--run", action="store_true", help="also run `forge test` when forge is installed")

    p = sub.add_parser("serve")
    p.add_argument("--port", type=int, default=8899)
    p.add_argument("--key", default="")

    p = sub.add_parser("oob")
    p.add_argument("--seconds", type=int, default=30,
                   help="listen window for interactsh callbacks (blind SSRF/XXE proof)")

    args = ap.parse_args(argv)
    Path(args.db).parent.mkdir(parents=True, exist_ok=True)
    store = Store(args.db)

    if args.cmd == "playbooks":
        for pb in load_playbooks().values():
            kind = "manual-only" if pb.manual_only else f"{len(pb.steps)} steps"
            print(f"{pb.id:<14} [{pb.bug_class}] {pb.name} — {kind} (from {pb.source_skill})")
        return 0
    if args.cmd == "scan":
        scope = Scope.load(args.scope)
        gate = Gate(mode="auto" if args.approve_active else "interactive",
                    approve_active=args.approve_active,
                    audit_path=BASE / "data" / "gate-audit.log")
        pb_ids = [s.strip() for s in args.playbook.split(",") if s.strip()]
        books = load_playbooks()
        unknown = [pid for pid in pb_ids if pid not in books]
        if unknown:
            print(f"unknown playbook id(s): {', '.join(unknown)} — run `playbooks` to list")
            return 2
        advisor = None
        if args.advise:
            from .advisor import DEFAULT_MODEL, advise
            model = args.model or DEFAULT_MODEL

            def advisor(store_, target_, _m=model):
                picks = advise(store_, target_, model=_m,
                               memory_path=BASE / "data" / "advice-log.json")
                for pk in picks:
                    print(f"  advisor: {pk['id']} — {pk['why']}")
                return [pk["id"] for pk in picks]
        run_id = Runner(scope, store, gate, BASE / "data", workers=args.workers).run(
            args.target, playbook_ids=pb_ids, advisor=advisor)
        c = store.counts()
        print(f"run {run_id} complete: {c}")
        return 0
    if args.cmd == "advise":
        from .advisor import DEFAULT_MODEL, AdvisorUnavailable, advise
        try:
            picks = advise(store, args.target, model=args.model or DEFAULT_MODEL,
                           memory_path=BASE / "data" / "advice-log.json")
        except AdvisorUnavailable as e:
            print(f"advisor unavailable: {e}")
            return 1
        print("advisor ranking (fatal-loss classes first):")
        for i, pk in enumerate(picks, 1):
            print(f"  {i}. {pk['id']} — {pk['why']}")
        return 0
    if args.cmd == "prioritize":
        from .advisor import AdvisorUnavailable, rank_leads
        target = store.assets()[0]["value"] if store.assets() else ""
        try:
            ranking = rank_leads(store, target,
                                 memory_path=BASE / "data" / "advice-log.json")
        except AdvisorUnavailable as e:
            print(f"advisor unavailable: {e}")
            return 1
        by_id = {f["id"]: f for f in store.findings("lead")}
        print("PoC priority (advisor round 2 — advisory only):")
        for i, item in enumerate(ranking, 1):
            f = by_id.get(item["id"])
            print(f"  {i}. #{item['id']} {f['title'] if f else ''} — {item['why']}")
        return 0
    if args.cmd == "auto":
        from .advisor import DEFAULT_MODEL
        from .autonomy import run_auto
        scope = Scope.load(args.scope)
        gate = Gate(mode="auto" if args.approve_active else "interactive",
                    approve_active=args.approve_active,
                    audit_path=BASE / "data" / "gate-audit.log")
        summary = run_auto(scope, store, gate, BASE / "data", args.target,
                           max_rounds=args.max_rounds,
                           model=args.model or DEFAULT_MODEL, workers=args.workers)
        print(f"auto campaign complete: {summary}")
        return 0
    if args.cmd in ("candidate", "docs-check", "kill-check", "poc-set",
                    "judge", "fileable", "verdict"):
        from .judge import CandidateBook
        book = CandidateBook(BASE / "data" / "candidates.json")
        if args.cmd == "candidate":
            if args.action == "add":
                cand = book.add(args.finding, args.title, args.loss_class,
                                args.hypothesis, args.prereq, args.fix)
                print(f"candidate #{cand['id']} created (finding {args.finding}, {args.loss_class})")
            else:
                for c in book.rows:
                    print(f"#{c['id']} [{c['loss_class']}] {c['title']} "
                          f"(finding {c['finding_id']}, poc={'yes' if c['poc_evidence'] else 'no'}, "
                          f"checks={len(c['kill_checks'])}/5)")
            return 0
        if args.cmd == "docs-check":
            from .judge import docs_check
            res = docs_check(book, args.cand,
                             [Path(x) for x in args.sources.split(",") if x],
                             [t.strip() for t in args.terms.split(",") if t.strip()])
            print(f"docs-check: {len(res['matches'])} matches, {len(res['intended_hits'])} intended hits")
            print(f"suggestion: {res['suggestion']}")
            return 0
        if args.cmd == "kill-check":
            from .judge import set_kill_check
            set_kill_check(book, args.cand, args.check, args.answer, args.evidence)
            print(f"kill-check '{args.check}' recorded for candidate #{args.cand}")
            return 0
        if args.cmd == "poc-set":
            from .judge import set_poc
            set_poc(book, args.cand, args.evidence)
            print(f"PoC evidence attached to candidate #{args.cand}: {args.evidence}")
            return 0
        if args.cmd == "judge":
            from .advisor import DEFAULT_MODEL
            from .judge import judge_advise
            try:
                v = judge_advise(book, args.cand, model=args.model or DEFAULT_MODEL)
            except RuntimeError as e:
                print(str(e)); return 1
            print(f"judge: {v['verdict']} — {v['why']} (advisory; the gate decides)")
            return 0
        if args.cmd == "fileable":
            from .judge import filing_gate
            cand = book.get(args.cand)
            status = ""
            for f in store.findings():
                if f["id"] == cand["finding_id"]:
                    status = f["status"]
            ok, missing = filing_gate(cand, status)
            if ok:
                print(f"candidate #{args.cand}: FILEABLE — all judgment gates pass")
                return 0
            print(f"candidate #{args.cand}: NOT fileable —")
            for m in missing:
                print(f"  - {m}")
            return 1
        if args.cmd == "verdict":
            from .verdicts import VerdictBook
            vb = VerdictBook(BASE / "data" / "verdicts.json")
            if args.action == "add":
                vb.add(args.program, args.ref, args.outcome, args.note)
                print(f"verdict recorded: {args.program} {args.ref} -> {args.outcome}")
            else:
                print(vb.reconcile(args.program, args.filed))
            return 0
    if args.cmd in ("poc-idor", "poc-race"):
        import json as _json
        spec = _json.loads(Path(args.spec).read_text(encoding="utf-8"))
        scope = Scope.load(args.scope)
        if args.cmd == "poc-idor":
            from .poc import idor_diff
            print(idor_diff(spec, scope, BASE / "data" / "evidence"))
        else:
            from .poc import race_fire
            print(race_fire(spec, scope, BASE / "data" / "evidence"))
        return 0
    if args.cmd == "findings":
        for f in store.findings(args.status):
            print(f"#{f['id']} [{f['status']}] ({f['severity']}) {f['title']}")
        return 0
    if args.cmd in ("verify", "kill"):
        store.set_finding_status(args.id, "verified" if args.cmd == "verify" else "killed")
        print(f"finding #{args.id} -> {args.cmd}ed" if args.cmd == "kill" else f"finding #{args.id} -> verified")
        return 0
    if args.cmd == "report":
        scope = Scope.load(args.scope)
        written = generate(store, scope.program, Path(args.out), platform=args.platform)
        print(f"{len(written)} report(s) written to {args.out}")
        return 0
    if args.cmd == "triage":
        from .triage import triage_leads
        counts = triage_leads(store)
        print(f"triage complete: {counts}")
        return 0
    if args.cmd == "contract":
        from .contract import scan_dir
        root = Path(args.path)
        if not root.is_dir():
            print(f"not a directory: {root}")
            return 2
        counts = scan_dir(store, root, program=args.program)
        print(f"contract scan complete: {counts} — leads are pattern hits, not bugs; verify by hand")
        return 0
    if args.cmd == "forge":
        from .forge import run_harness, scaffold
        root = Path(args.path)
        if not root.is_dir():
            print(f"not a directory: {root}")
            return 2
        out = Path(args.out) if args.out else BASE / "data" / "forge-harness"
        counts = scaffold(store, root, out)
        print(f"forge scaffold: {counts} — a scaffold is not a proof; wire the real contracts, then run forge test")
        if args.run:
            res = run_harness(out)
            print(f"forge test ok={res['ok']}: {res['note'][:400]}")
        return 0
    if args.cmd == "serve":
        from .console import serve
        key = args.key or secrets.token_hex(8)
        serve(store, key, port=args.port)
        return 0
    if args.cmd == "oob":
        from .oob import capture
        res = capture(seconds=args.seconds, evidence_dir=BASE / "data" / "evidence")
        if res["ok"]:
            print(f"payload host: {res['payload']} — interactions logged to data/evidence/")
        else:
            print(f"oob unavailable: {res['log'][:200]}")
        return 0 if res["ok"] else 1
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
