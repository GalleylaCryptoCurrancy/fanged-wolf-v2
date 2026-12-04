# Tools V2 — arsenal acquired 2026-12-01 → 2026-12-04

Manifest only: this repo describes the tools, their versions, and the
exact rules for invoking them. The tools themselves live on the
operator machine (paths below); no binaries or virtualenvs are copied
into this repo.

## AI-security tooling — venv `~/workspace/ai-sec-tools/.venv`

Installed 2026-12-01 from the aihackingtools directory audit. All
Apache-2.0. Run them through the venv's interpreters/entry points.

- **garak v0.17.1** (NVIDIA) — LLM probe battery for in-scope LLM
  endpoints. Wired into the `hunt-llm-ai` skill as the standard first
  pass. Its output is a *lead*, never a finding.
- **mcp-scanner** (Cisco AI Defense) — scan any third-party MCP
  server's tool descriptions with `--analyzers yara` **before**
  connecting it. A clean result is not a guarantee.
- **modelscan** (Protect AI) — scan downloaded model files for
  code-execution-on-load before loading them.
- **agentic-radar v0.14.2** (SPLX) — static risk scan of agent code
  built on LangGraph / CrewAI / n8n / OpenAI Agents / AutoGen. Use it
  when a bounty target is an agent app on one of those frameworks.

## penthera v2.5.0

Offline rule-based scanner (danoszz, MIT, zero dependencies) at
`~/workspace/penthera/`: repo secrets/injection patterns, dependency
behaviour, and an `agents` audit of skills/MCP/hooks.

- Run **only** as `node ~/workspace/penthera/bin/penthera.js` —
  never `npx -y`.
- Correct invocations: `--repo <path>` for a white-box repo scan,
  `agents [path]` for an agent-config audit.
- Role: the measured first pass in the install gate for
  user-supplied repos/skills, and a pre-publish scan of our own
  repos (this repo included). Findings are leads; the manual read
  still decides. On a clean pass, quote its "Not checked" section.

## 40X bypass — recon step 40X

- **nomore403** (devploit) and **4-ZERO-3** (Dheerajmadhukar) —
  installed 2026-12-01 as recon step 40X for 403/401 surface
  expansion. Use is restricted to legitimate programmes whose scope
  covers the target.

## RapidDNS — rapiddns.io

Passive-DNS recon source (hosted service, nothing to install): 11B+
indexed DNS records (A/AAAA/CNAME/MX/NS) for subdomain enumeration
and reverse-IP (same-IP) pivots.

- Free account registered 2026-12-04 via GitHub sign-in
  (GalleylaCryptoCurrancy), **FREE plan: 1,000 records per query**
  (guest tier is 100, first page only). API/CLI access is paid
  (Pro $10/mo+) and is *not* used.
- Discipline: data is passive/historical. Every record it returns is
  a lead — verify live (our own resolution / httpx) before treating
  a host as alive or in-scope. Respect the web rate limit
  (30 req/min/IP); no aggressive scraping.

## bugbounty.fyi

Cross-platform program aggregator (26 platforms) adopted 2026-12-01
as a reference source: the "Fresh to hunt" feed (programs launched /
scope added ≤30 days) is the early-warning lane for new scope, and
its sister site bugbounty.wiki (91,733 disclosed reports) is
anti-duplicate context. Aggregator data is a **lead, never proof** —
always verify on the official program page before acting.
