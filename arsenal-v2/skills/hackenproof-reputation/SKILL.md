---
name: hackenproof-reputation
description: HackenProof reputation mechanics — free profile points, earned points per verdict, observed program rep gates, and the climb strategy. Use when planning HackenProof work, checking whether a program's rep gate is reachable, or sequencing bootstrap reports to unlock higher gates.
---

# HackenProof Reputation System

Reference table distilled 2026-12-03 from the Dexanode/bug-bounty-skill-dexa
collection (user-directed take; source repo carries NO LICENSE file —
internal use only, do not redistribute). Cross-checked against our own
account state: @freeday sits at exactly 80, matching the profile maximum
below. Re-verify numbers on the platform before acting — gates and
point values can change.

## Free points — profile completion (max 80)

| Profile field | Points |
|---|---|
| Avatar | +30 |
| Country | +10 |
| Bio | +20 |
| Social links (GitHub / X / etc.) | +20 |
| **Maximum free** | **80** |

Complete the profile FIRST, before hunting — 80 points already opens
every program gated at ≤80.

## Earned points — per report verdict

| Verdict | Points |
|---|---|
| Critical | +100 |
| High | +50 |
| Medium | +30 |
| Low | +10 |
| Informative | +2 |
| Duplicate | +5 |
| N/A | **−5** |
| Spam | **−20** |

Bounty score = total earned bounty / 100. Hacker score = reputation
score + bounty score. Note the asymmetry: a duplicate still GAINS
points (+5), an N/A COSTS points (−5) — on this platform a sloppy
filing is worse than a late one. This reinforces the standing rule:
kill disproven candidates, never file them.

## Observed program gates

| Program | Rep required |
|---|---|
| Zynk Protocol | 150 |
| Starknet (all 3 programs) | 150 |
| Multipli Smart Contracts | >150 (confirmed at our submit flow 2026-12-03) |
| 1inch Smart Contract | 100 |
| STBL Smart Contracts | 100 |
| Treehouse Smart Contracts | 100 |
| HackenProof (own platform) | 100 |
| Arcadia Finance | 50 |
| Momentum | 50 |
| Whitechain Bridge | 50 (confirmed open for us 2026-12-02) |
| Hyperbridge Protocol | 0 (none listed) |

## Climb strategy

1. Profile complete → 80 pts (done for @freeday).
2. Hunt 0-rep or ≤80-rep programs; bank valid reports.
3. 1 Medium (+30) → 110: opens the 100-tier.
4. 2 Mediums (+60) → 140: one step from 150.
5. 1 High (+50) + 1 Low (+10) → 140; 1 Critical (+100) → 180: opens
   everything.

Our live position (2026-12-03): rep 80; the Multipli H7 finding
(High) is blocked by the >150 gate, so the bootstrap path runs
through low-gate programs first (Whitechain at 50, Hyperbridge at 0)
using already-drafted verified findings — every accepted report is
both payout and ladder rung. Platform rule that shapes sequencing:
reports must be filed within 24 hours of discovery with a working
PoC, so a bootstrap finding cannot be stockpiled — hunt, prove, and
file inside the window.
