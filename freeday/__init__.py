"""Fanged Wolf — the full workbench: Lone Wolf v2.0 plus the judgment layer.

Built on Freeday The Faunder v0.5 and Lone Wolf v2.0 (same house
codebase, original code by FREEDAY) plus the part that decides wins
and losses: structured candidates, the docs/semantics check, the
kill-checks, executable PoC harnesses, an LLM judge applying the
house rules, a strict filing gate, and verdict-batch reconciliation. The advisor only advises — the scope guard and the
approval gate stay in charge, and scanner output is still only a lead
until a human PoC verifies it.

Hard rules baked in (the house rules):
- No scope file, no run. Out-of-scope targets are refused, always.
- Scanner output is a LEAD, never a finding. Findings are filed only
  after a human-verified PoC; this tool never auto-files.
- Active/intrusive steps pass an approval gate first.
- The advisor is opt-in; nothing is sent to a model provider unless
  the operator asks for advice.
"""

__version__ = "2.0.0"
PRODUCT = "Fanged Wolf"
