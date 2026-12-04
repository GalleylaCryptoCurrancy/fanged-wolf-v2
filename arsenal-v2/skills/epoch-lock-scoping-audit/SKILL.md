---
name: epoch-lock-scoping-audit
description: Audit lock/escrow/hold patches for scoping bugs — a fix that only closes the degenerate N=1 window while the lock amount fails to scale with the exposure window N. Use when reviewing a lock, escrow, vesting, session, or stipend patch that was written after an incident, especially one anchored to day/epoch boundaries.
---

# Epoch-Lock Scoping Audit

Distilled 2026-12-03 from the Dexanode/bug-bounty-skill-dexa collection
(user-directed take; source repo carries NO LICENSE file — internal use
only, do not redistribute). Worked example in the source: Morpheus
SessionRouter stipend day-lock (PR #830/#833, Jul 2026).

The pattern: a patch written after an incident enforces the incident's
invariant only for the degenerate case that was demonstrated (N=1). The
lock amount stays constant while the exposure grows with N, so the
fraction that escapes the lock is (N-1)/N — the longer the window, the
more completely capital can be recycled inside it.

## Method

1. **Extract the invariant from the incident record, not from the code.**
   Quote it verbatim (e.g. "used consumer stake cannot be recycled
   inside the same UTC day to draw another stipend against the same
   MOR"). The patch is measured against THAT invariant, not against
   the reporter's taste or the team's framing.

2. **Test the lock window: N=1 vs large N.**
   - Identify the duration variable N (days / hours / epochs).
   - Key question: how much is locked as a FUNCTION of N?
   - Red flag: the lock is constant in N (e.g. only the last day's
     consumption) while exposure grows with N.
   - Anchor hunt: `max(x, startOfWindow_)` / `min(x, endOfWindow_)`
     inside a lock-duration computation silently redefines "the
     period" as only the final window. Example shape:
     `sessionEnd - openedAt.max(startOfEndDay)` → duration counts
     from 00:00 UTC of the last day only.
   - Check capped locks too: `userStake.min(stipendToStake(<lock of
     last window only>))`.

3. **Self-dealing test.** The exploit must work with no counterparty
   (attacker = consumer + provider at once, bidding against itself).
   Risk-free + repeatable = High candidate, not theory.

4. **Comment-vs-code check.** A comment claiming wider coverage than
   the code implements ("the epoch the stipend was drawn against"
   while the code locks only the last epoch) is the signature of a
   scoping bug, not of a conscious design decision.

5. **Bug-vs-design verdict.**
   - BUG if: (a) the patch fails to enforce the invariant it was
     written to enforce; (b) comments claim more than the code does;
     (c) impact grows with N and is self-dealable; (d) no document
     records the narrower behaviour as a deliberate exception.
   - DESIGN if: the behaviour is explicitly documented as a
     trade-off and the invariant does not demand otherwise.
   - Kernel of truth not to misread: stake for epochs that have
     ALREADY CLOSED may legitimately be released; what must stay
     locked is exposure for epochs still open. A coherent time gate
     (full release when a late close rolls into the next window) is
     legitimate — capital cannot draw against a window that has
     already passed.

6. **Dedupe against the original bug.** Original bug = release
   TIMING (late-close full refund). This bug = lock AMOUNT (only the
   last window locked). Different mechanism = NOT a duplicate — but
   the report must name both explicitly so triage sees a residual
   patch gap, not a re-report.

7. **Quantified impact.** Over-issuance ≈ 2x stipend per unit capital
   per cycle; network-wide ceiling = the daily draw budget. Always
   quantify in tokens + USD per the program's template.

## Red-flag cheat sheet

- `.max(windowStart)` / `.min(windowEnd)` inside a lock/hold duration
  computation
- Lock capped by the last window's value
- Comment says "only while … is still open" while the anchor is
  end-of-session
- Patch born from a degenerate-case (N=1) incident, generalised
  without a large-N test
- Close/reopen inside 1 tx / 1 UTC day not checked by the patch

## Standard PoC shape

Fork test: open an N-day session → claim → close mid-final-day →
assert ≥ (N-1)/N of the stake is back the same day → reopen and draw
again. Report: file:line of the patch + the anchor line quoted + the
(N-1)/N pass-through fraction + the self-deal path + the violated
invariant quoted verbatim + the bug-vs-design argument
(comment-vs-code) .
