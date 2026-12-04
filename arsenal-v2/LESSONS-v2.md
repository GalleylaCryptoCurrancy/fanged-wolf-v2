# Lessons V2 — hard-won rules added after the original Fanged Wolf upload

Distilled from our own operating record (AGENTS.md) after the batches
that taught them. Each lesson is stated at the level of the *pattern*,
not the single incident, so it fires on its siblings too.

## 1. GHOST Weaver — two replay patterns (mandatory checklist for every claim/mint/bridge/vesting/airdrop audit)

Source: public report by ediology on the GHOST Chain bounty forum
(thread #100), resolved and fixed by the team (commit f72387c9).

- **An anti-replay key that mixes in caller-chosen input is not
  anti-replay.** If the guard/nullifier key hashes a parameter the
  caller picks freely (session, epoch, round, chain, free nonce), the
  guard is bypassed by simply changing that parameter. Always check:
  (a) does the function validate the parameter against active state
  (e.g. `session == CurrentSession`)? (b) is the replay key bound to
  the *identity of the claim* (root, leaf, amount, recipient) rather
  than caller-controlled bookkeeping? Asymmetry between sibling paths
  is a strong tell: in Weaver the UTXO path was safe (key without
  session) while the EVM path leaked (key with session). When one path
  binds identity and another doesn't, the loose one is almost
  certainly an oversight, not a design choice.
- **Finalization state copied forward without reset = cross-session
  replay.** Advance/finalize logic that carries the old root/state
  into the next session/epoch without resetting it, combined with old
  entries that are never pruned and a permissionless/unsigned claim
  function, lets an old proof be drawn once per session that still
  holds the same root — repeatable without bound. Always check: does
  the advance path reset per-session state? Are old roots pruned? Can
  a proof verify against *any historical* session, not just the
  active one?
- **Confirmation rule (reinforced by this case):** a team's claim that
  "the state is not reachable" can only be settled by a PoC that runs
  on the target's *own production path* (validator attestation + block
  initialization), not by manual storage injection. A manual-injection
  PoC will be dismissed by triage as fabrication.

## 2. Anti-duplicate — proprietary context beats the model

Every hunter now runs the same frontier models, so a generic prompt
only delivers you into the duplicate queue. The edge is not the model;
it is the **proprietary context** fed into the harness: past reports,
per-program known-issue / anti-dup lists, and harvested triage
replies. Practice: maintain the anti-dup baseline from payout ledgers,
harvest every triage rebuttal into the known-issue list, and feed that
context into *every* audit/bounty engagement. Never start a hunt from
an empty prompt.

## 3. GitHub Private Vulnerability Reporting discipline

Learned filing the Isobath advisory.

- Fill the private advisory form carefully **once**, submit **once**.
  Never hammer Submit to guess at the cause of the generic banner
  "Advisory could not be created." — every failed attempt still counts
  toward the advisory-creation rate limit ("You've reached the limit
  for creating advisories right now"), and GitHub does not publish the
  limit's duration.
- The "Affected products" block is the prime suspect for generic
  rejections (in the Isobath case, Ecosystem "Other" / free-form
  package was rejected; once the block was removed the message changed
  to the rate limit, not a form error). Default: do **not** add the
  Affected products block unless the program explicitly asks for it.
- If you do hit the rate limit: **stop**; do not retry hourly. Keep
  the filled form (browser tab preserved / refill from the FILING
  file), then retry **once** after a long pause (overnight). A private
  filing is never minute-urgent — what matters is that the form is
  proven clean before the first submit.

## 4. Polymesh lessons — batch 1 (8/8 not-eligible, $0) and batch 2 (4/4 scope-bypass reports closed as intended design)

- **Upstream parity = dead on arrival.** If the behaviour is identical
  to upstream (Substrate/library) and there is no protocol-specific
  path, it is outside the written scope — kill the candidate *before*
  building the PoC.
- **A manual recovery path is a closing signal.** If the team can
  answer "the user/issuer can fix it themselves through normal use"
  (revoke auth, re-add agent, create_proposal), the finding will
  almost certainly be closed as known behaviour. The candidate's value
  collapses unless the recovery path itself is broken.
- **Private duplicates are invisible.** The anti-dup list built from
  public audits does *not* catch other researchers' private reports
  (two of ours were already reported — and paid — months earlier).
  Consequences: (a) popular, obvious surfaces are most likely already
  reported — prioritize surfaces few researchers visit; (b) filing
  speed is a real edge — never hold a valid finding back waiting for
  a perfect batch.
- **Triage replies are anti-dup intel.** Harvest every rebuttal from
  the receiving team into a known-issue list for the next sweep; a
  behaviour the team has called intended/known is never re-worked as
  a candidate.
- **Discretionary programs have no floor.** A pile of Lows has low
  expected value; concentrate on a few heavy candidates. Quality over
  quantity counts double in such programs.
- **Check the control's semantics first** (batch 2): before claiming
  a check is "missing/bypassed", read the official definition of what
  the control is actually *meant* to restrict (the semantics docs, not
  just the mechanical spec). In Polymesh, asset scope bound only
  administration of the asset *as an agent* — not key actions over
  one's own balance; four PoCs proved a mechanism the control never
  claimed to guard. Mandatory pre-PoC question: "does this loss occur
  inside the territory the control *promises* to guard, per its
  defining documents?"

## 5. Aturan Ketelitian — accuracy rules for every audit/bounty engagement

Core principle: behaviour that *looks* like a bug may be deliberate
design; do not be fooled by a skim of the code. Always verify against
primary sources (docs, test repo, prior audits, scope text) *before*
investing work and PoC effort. (From the Aave V4 0/8 loss, where all
eight jury rebuttals won through this route.)

- **Before filing any "missing check / design" finding** in a
  Sherlock-class program: grep the protocol docs, the test repo, and
  prior audit reports for the *exact* behaviour you want to report.
  If the behaviour is documented, asserted by the test repo, or
  acknowledged by a prior audit as intended design → the candidate is
  **killed**, not filed. A PoC proving the behaviour occurs is *not*
  enough when the behaviour is intended.
- **Before reporting any triage/verdict outcome:** read *all*
  decision emails/notifications in the batch and reconcile the count
  against the number of reports filed. Never report a subset as
  "still pending" without a thorough inbox sweep — the Aave V4 count
  error (reported 6 invalid + 2 pending when all 8 had already been
  decided in the same batch) must never repeat.
