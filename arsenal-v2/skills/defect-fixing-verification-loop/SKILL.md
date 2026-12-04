---
name: defect-fixing-verification-loop
description: Phases 2–4 of the four-phase defect procedure — preparation (freeze population, materials, and pass definition before any fix), fixing under production discipline, and the final check (structure-derived census, differential equivalence, pre-closure attack). Use when running a fix program for defects found by the defect-discovery skill, or when verifying a frozen fix candidate as a whole.
---

# Defect Fixing and Verification Loop — Phases 2–4

Adapted 2026-12-04 from Chisiki1/muse-agent-operations-kit
(defect-fixing-verification-loop.en.md), MIT License © 2026 Chisiki1 —
user-directed take. Companion to the `defect-discovery` skill (Phase 1),
whose definitions of population / evidence / finding / defect class are
canonical and not redefined here.

Entry condition: the derivation handoff package (evidence-linked
population + separate unconfirmed pool, candidate-gate records, coverage
statement, diagnosticity inventory). A package missing any element is
RETURNED to derivation and the gap recorded as a derivation defect —
never repaired inside the loop. Everything Phase 2 fixes is fixed
against the package and the target's REAL code and records, never
against summaries of them.

## Phase 2 — Preparation (freeze before any fix exists)

**§2.1 Population, evidence-linked.** An item enters the fix-list body
only with an evidence link (failing repro/record, real code location with
quoted span, log timestamp, measurement). No evidence → unconfirmed pool,
excluded from design, implementation, and body counts. Always report
counts in both classes. Rechecks collate against source audit records and
real code, never derived design docs or earlier summaries; a root-cause
column is a claim needing the same evidence link — leave the mechanism
unnamed when evidence shows only the symptom. Separately enumerate the
BEHAVIORAL defect class: defects defined by an observable quantity, not a
code location (lag growth, stalls, progress not advancing) — one item per
observable quantity (progress cursors, lag fields, counters, timestamps)
whose healthy behavior the main purpose requires, acceptance stated as a
measurement on the final form. Item numbers are stable for the program's
life; list changes are diffs, never regeneration/renumbering from a
summary; when numbering ever changed, sweep mechanically for dropped
items and restore them with provenance. Property/proof-obligation items
carry two extra mandatory fields: the diagnosis work and the change (or
explicit "no change" + reason) — no diagnosis and no change = unstarted,
however far proof arrangements progressed; stage rulings must include the
actual change for central items or name its absence.

**§2.2 Material specification, fixed with the proposal.** A fix proposal
is complete only when it also fixes the materials verification will need:
inputs/states fixtures must present, observable quantities they must
expose, execution range drivers must cover. A proposal without a material
spec is unfinished. A material shortage during execution is a named
material request (which material, which form, for which judgment),
supplied in one batch — never a stop and never an improvisation.

**§2.3 Contract-dependency check.** A fix changing a gate, proof
condition, or coverage judgment changes a contract between components.
Enumerate the evidence flows (which component demands which evidence,
which supplies it) and make ACYCLICITY a completion condition — a cycle
is a design deadlock, found here by enumeration, not in operation. Keep
attribution (origin explainable) and composition (assembled state safe)
as distinct proofs; the first never establishes the second. When a fix
restates a purpose into acceptance conditions, check for WEAKENING: if
the conditions are weaker than the purpose, surface it as an explicit
judgment item before final judgment.

**§2.4 Design gate: the frozen counterexample checklist.** All
counterexamples from adversarial verification (reproduced defects,
refuted affirmations, escaped defects analyzed afterward) form ONE
frozen regression checklist. A design passes only by addressing EVERY
item in writing before verification begins (why its shape cannot occur,
or how it is handled). Verification then runs as ONE pass — full
checklist re-executed + coverage confirmation — never incremental patches
against the most recently named counterexample. If a gate failure shows
the frame itself is wrong (population from the wrong source, no fixed
point, unbounded dimension space), adjudicate a RESTRUCTURING instead of
accumulating rounds. Every reproducible confirmed defect enters the
permanent regression set as a test red on the defective version, green on
the fixed version, re-run before/after later fixes and in full at freeze;
an irreproducible defect keeps a stated reason instead of a test.

**§2.5 Pass definition: no home-made gates.** Passing is defined from the
MAIN PURPOSE and fixed in this phase. A gate not derivable from the
purpose (an invented soak duration, waiting period, count threshold)
never enters the definition — it consumes time exactly like a real gate
and certifies nothing. Derive every new number from the problem's
structure or from measurement of the real artifact; never place a fixed
value on a recovery/stop/diagnostic route; never use a widely-varying
measured quantity as a fixed cutoff. Removing a non-derivable condition
later is a preparation correction, recorded as such — not a lowering of
the standard. All judgment items needing the requester are batched into
one list NOW, covering all remaining phases; a judgment item surfacing
after Phase 3 starts is a preparation defect.

## Phase 3 — Fixing

**§3.1 Phase separation.** Fix ALL in-scope items, freeze the candidate,
and only then verify. Never alternate fix/verify per item: intermediate
verifications certify a form that later fixes change, and later fixes'
defects are born after the checks meant to catch them. Probes/tests the
fixer refines against are construction material, not verdicts — a test
the loop refined against is never cited as the fix's evaluation. Build
each item's discriminating acceptance BEFORE the fix (§3.2), execute the
verdict against the frozen form. A defect discovered mid-fix is proof the
enumeration failed: return to Phase 1/2, re-enumerate, re-fix the list,
resume. Enumeration quality metric = count of mid-fix discoveries;
target zero; each is recorded as an enumeration defect, not progress.

**§3.2 Production discipline (order of preference, not a menu).**
- Smallest change, closed end to end. The fix's unit is the range where
  the protected property holds end to end, not the reported instance.
  Define correctness before fixing: behavior changed + properties
  preserved, observable from normal entrances. Approve the integrated
  version when work is split, not the parts.
- New mechanisms are admitted, not assumed: only when the defect cannot
  close without one, judged across items (one mechanism may serve a
  family). "New mechanism" is judged from the diff (any new function,
  state, retention, path, file, or replaced method). Admission requires:
  (1) an implementation record naming why existing paths are
  insufficient; (2) the mechanism's own closure disposition (call, data,
  shared-state graphs) in the same round; (3) defined acceptance behavior
  for unanticipated states ("wait, record, or surface") per input class,
  defined at design time; (4) an adversarial pass by a non-author context
  (§3.3). Count mechanisms at every freeze and carry the count in closure
  evidence; growth carries a stated reason.
- Scope from the root cause's sibling forms, enumerated from the root
  cause — not the one form a probe proved. Composite root cause → close
  every component's missing/deformed form in the same fix. Deliberate
  semantic changes: sweep the standing test corpus for tests pinning the
  superseded semantics and disposition them explicitly in the bundle.
- Failure folded into values: converting an exception/failure/unobserved
  state into a value (null, false, empty, legacy shape) requires
  verifying in real code how EVERY consumer interprets that value when it
  means failure. Build the consumer list by mechanical extraction,
  following relays — never from the fixer's self-report.
- Strictness increases carry a normal-input trial on REAL inputs,
  including legacy shapes present in the frozen tree and restart/
  migration-only shapes; verify no existing path (restart, migration,
  fallback, retry) bypasses the new refusal. An untriallable refusal
  stays undetermined; the fix does not close.
- Symmetric application: apply a declared discipline to every face it
  covers; count faces mechanically; declared count must equal applied
  count before closing. Never write "applied to both" without the face
  list and per-face marks.
- Interface-meaning changes are standalone units: diff touches only that
  interface + its consumers; closes only when every consumer is verified
  in real code in the new meaning. A small change IS semantic whenever it
  alters values on success/failure paths.
- Ordering changes enumerate intermediate states: for each changed step,
  what remains if failure hits immediately after it, and what happens
  twice on retry — including the fix's own commit steps (a commit that
  survives a persistence failure moves after the persistence or rolls
  back alone).
- Declarations are introduction surfaces: re-derive every declaration,
  enumeration, summary, and harness expected value mechanically from the
  final real code, collated bidirectionally — never from memory or the
  previous version's text.
- The fix's own delta is a first-class population: mechanically enumerate
  every new/changed function, path, flag write, ordering in the fix diff
  and give it its own independent falsification pass. Regenerate every
  gate population from the state WITH this round's diff applied; judging
  this diff against last round's closure is prohibited.
- Acceptance is built before the fix: each item's probes exist and have
  been RUN against the un-fixed tree, failing set recorded; a probe that
  doesn't fail on the broken form is repaired/replaced before authoring.
  A probe's pass counts only when it demonstrably reached its target
  branch (unique content / non-registration assertion where caches are
  shared; fixture premises asserted). Classify probe failures as product
  vs instrumentation before counting. A non-deterministically
  reproducible defect closes only via structural fix + confirming read,
  with the probe kept as boundary guard.
- Verification code is under the same discipline: allowed results derive
  from the declared property and the REFERENCE version's behavior, never
  from the fixed code; observation functions are written from points
  outside the mechanism; stubs' returnable sets are collated against the
  real callee's; expectations a behavior-changing fix touches are audited
  for provenance (an old expectation may freeze the defective form as
  "correct").
- Single observations, raw bindings: judge and use ONE observation of an
  input (a check and the processing it guards observing separately is a
  defect surface); bind the first read's RAW representation for later
  comparison, not a re-derived/normalized form.
- Light closure (minimal change inside an existing mechanism) requires
  ALL four: (a) no contract/consumer-meaning change, (b) no new path or
  state, (c) actual connection to existing paths verified by mechanical
  extraction, (d) no state combinations touched. Diff smallness is not a
  condition.

**§3.3 Adversarial pass at the proposal stage.** Taken before the
bundle's gates close, from non-author eyes: (1) an external reviewer
(frontier model or non-author agent) — record its divergence from the
author's plan and the adoption rationale per point; or (2) only when no
external eye exists, the supervising side personally executes the full
judgment discipline, recording reduced independence and discounting it at
the final check. Absence of a reviewer never licenses skipping judgment.
When a review catch improves on the author's plan, extract the learning
at event time (the pattern in the author's plan, which discipline item
should have covered it, any gap in the discipline itself). At brief
stage, scan the design for UNDECIDED points (states/failure forms with no
decision in the design text): each is decided by amendment before
authoring or recorded as an accepted limit with its observation point.
Give the author the same structural enumeration the review will use, to
dispose cell by cell (satisfied / not applicable + reason / fixed). For
combination-decided surfaces (ordering, interruption/restart points,
second occurrence, reverse order, equal values, second-actor
interleaving) the enumeration is a PRODUCT over the applicable
dimensions with the cell total recorded — a per-axis list does not
satisfy this rule.

## Phase 4 — Final check

**§4.1 Population from the target's structure.** Never build the final
check's population from accumulated evidence (change list, incident
history, fixer declaration) — by construction it holds only shapes that
already failed once. Derive it mechanically from structure. Standing
frames:
- States × exits: every state of each state machine × exit existence and
  reachability. A state with no exit, or an unreachable exit, is a cell
  to dispose.
- The wait-dependency graph, enumerated in full: every cycle is a cell;
  name the mechanism that breaks it and demonstrate DYNAMICALLY that it
  fires and releases the wait — a named-but-never-observed mechanism does
  not dispose the cell.
- Deployment surface × canonical source: every deployed file collated
  against its canonical source, including duplicated copies.
- Diagnostic emission points × information loss: does each record
  preserve what identifies the cause (which input was missing, which
  condition was waited on)? Fed by the diagnosticity inventory.
- Cross-component identifiers × defensive handling: every boundary-
  crossing identifier read × whether the reader handles absence,
  deformation, reuse defensively or trusts the value.

**§4.2 Frame census.** Before judging any cell, generate every
applicable frame's population mechanically and record cell totals. The
census is mandatory: one ungenerated applicable frame → the pass is
WITHHELD (a judgment over an ungenerated frame is indistinguishable from
one over an empty frame). A frame may be retired only with a recorded
reason; frames may be added from the target's structure. Record: frames
generated, cell totals, cells judged, unjudged cells listed —
completeness is these numbers, not an impression.

**§4.3 Differential equivalence — the core verification leg.** Do not
measure progress by defects found. Run the same inputs through the
reference version and the candidate; compare the WHOLE observable
trajectory; pass = zero deviation across the covered domain. Build the
coverage population mechanically (changed functions, states, branches)
and state the termination condition in its terms. Every surfaced
difference is classified intended (traced to a fix item) or unintended
(a finding). Where the reference can't be the oracle (no counterpart, or
the reference shares the defect), use specification-confirmed metamorphic
relations and mark those regions explicitly. Differential equivalence is
separate from backtesting/regression (known defects stayed fixed) — this
leg answers "identical wherever the fix intended no difference". A new
detection leg earns gate status only after a backtest on known defects
(per defect: input present / path reached / difference detected /
correctly adjudicated); regions never exercised are recorded as
unevaluated, never as passed. Reading-based inspection is confined to
surfaces that cannot be driven mechanically; the rest stays as named,
explicit residue.

**§4.4 Adversarial pass aims at the population, not the items.** The
skeptic's question is not "which items are missing" (item hunting
inherits the population's frame) but "which FRAME is missing from this
generation" — a frame the target's structure implies, a dimension
generated too narrowly (single actor where a second exists, single
occurrence, production env where recipients' envs vary), an edge class
the graph extraction cannot see. Incident-derived countermeasures are
registered only at frame level (which frame, which generation rule,
which cell class) — an incident-shaped countermeasure fires only on that
incident's recurrence, never on its siblings. This pass also re-aims the
skeptical re-review of affirmative dispositions: not only "is this
affirmation wrong" but "was its target set generated inside a missing
frame".

**§4.5 Pre-closure attack step.** Before closure, an independent context
that did NOT generate the population tries to construct ONE item outside
it (one state, wait cycle, emission point, identifier read, input shape
the census never produced). Success → the population GENERATION is the
defect: return to §4.1, repair the rule, regenerate, re-judge. Failure,
with attempts recorded, is part of the closure evidence. No attack step →
no closure: an unattacked population certifies only its own generation
rules.

**§4.6 Staged convergence and the fixed point.** Judge in stages:
Stage 1 fix-scope closure (frozen objectives carry completion evidence,
permanent regression set green, no known unresolved major defect);
Stage 2 behavioral readiness (differential-equivalence leg reproduces on
required paths, no unexplained major difference); Stage 3 live readiness
(operational gates pass with EVENT COUNTS recorded alongside elapsed
time — quiet elapsed time without the target events is a hold, not a
pass). Unexecuted / incomparable / undecidable results are their own
recorded class, never summed into zero. The fixed point (reference
behavior, closed item list, recorded decisions, core invariants) is named
in ONE document before rounds run; a whole-tree population tests coverage
of that scope and never creates new scope by itself — an out-of-scope
finding enters as an explicit scope-change decision. Core vs tail is
separated by reachability evidence; residual items are recorded with
observation point + re-judgment condition and carried to the final
decision, never silently dropped; reclassifying a reachable core risk as
residual to finish is a guarantee change, not a disposition. Measure
convergence continuously: per group, classify every new finding as new
dimension / new form in a known family / closure, tallied at every
milestone; convergence evidence is defined in advance as a full
confirmation round with zero new dimensions. A group not decreasing over
two rounds, or producing a late blocking finding, first rebuilds its
enumeration as a dimensional product (§3.3) and re-scopes; if the product
shows the space cannot close in the remaining rounds, escalate then, with
the enumeration as material. Report introductions WITH denominators (per
frozen version: opening remainder, additions, closures, reopens,
introductions per changed bundle; first drafts and revision passes as
separate introduction classes; unknown origin separate). Record every
later finding on two axes — origin (pre-existing / introduced by this
fix / unknown) and why it passed (missed by population / path not
reached / wrong criterion / integration gap). "Found after the fix" is
not "caused by the fix".

## Records of the loop

Reported in the shared format (see `defect-discovery`): the phase record
(population as fixed in Phase 2 in both count classes; material requests
raised and supplied; judgment items and dispositions), the census record
(frames, cell totals, cells judged, unjudged cells, pre-closure attack
outcome), the convergence record (new dimension / new form / closure per
group; introductions with denominators and origin axes), and the fixed
point with every scope change admitted against it. The read-back rule
applies to every record: complete only after read-back to the final line,
with byte count and tail content reported alongside the completion claim.
