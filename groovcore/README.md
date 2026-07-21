# ⚙️ GROOVCORE v2.0 — Sovereign Operating Platform

> Groovcore is NOT another AI assistant. It is the enterprise orchestration platform of the
> Letlape House of ORA Universe. **Every request flows through Groovcore. Nothing bypasses Groovcore.**

## Phases 1–5 — COMPLETE ✅ · v2.0 Wave 1 — PLATFORM ✅

> 👑 **v2.0 — Groovcore is now a platform, not an application.**
> Principle Zero: *Nothing bypasses Groovcore. Nothing is hardcoded inside Groovcore. Everything plugs into Groovcore.*

| v2.0 Wave 1 | Status | Exposes |
|---|---|---|
| **Plugin Runtime** | ✅ | `/platform/plugins` `/platform/health` — one lifecycle (`initialize/start/stop/health/capabilities/version`), dynamic discovery via `groovcore.plugins` entry points, failure isolation (a fallen plugin never takes the platform down) |
| **Capability Registry** | ✅ | `/platform/capabilities` `/platform/capabilities/{cap}/resolve` — Task → Registry → Best Plugin → Best Agent. Stopped plugins vanish from resolution |
| **Event Envelope v2** | ✅ | Every event carries `correlation_id` `causation_id` `trace_id` `actor` `tenant` + **HMAC-SHA256 signature** — the bus seals events at the gate; tampering breaks `verify()` |

**Proven live:** 8/8 built-in plugins RUNNING · `veto:generational` resolves → plugin `orchestrator` → agent **elephant** · `temple:invoke` → **kamara** · TaskRouted events sealed with correlation ids + signatures · 107 tests green, 100% backwards compatible.

| Module | Status | Exposes |
|---|---|---|
| **Identity Service** | ✅ | `/auth/login` `/users` `/roles` `/tokens/verify` — JWT, RBAC (NEO/COUNCIL/AGENT/EXTERNAL), API keys |
| **Event Bus** | ✅ | Canonical signed events — Redis Streams in prod, in-memory in dev |
| **Monitoring** | ✅ | `/health` `/metrics` `/audit/events` — structured JSON logs, Grafana-ready |
| **Secrets Manager** | ✅ | Vault abstraction — env backend + Azure Key Vault adapter, rotation support |
| **Agent Orchestrator** | ✅ | `/agents` `/tasks` — registry, discovery, heartbeat/health, lifecycle, least-loaded task routing |
| **Governance Gateway** | ✅ | `/governance/directives` `/decisions` `/constitution` `/ledger` — NEO → Kgosi Tau → Elephant veto → hash-chained audit → blockchain anchor |
| **Workflow Engine** | ✅ | `/workflows` `/runs` `/approve` — DAG execution: task → governance → approval gates → compensation on failure |
| **Cloudflare Edge** | ✅ | `/edge/zones` `/edge/zones/{zone}/dns` — live DNS command of the domain fleet (token from secrets manager, NEVER the repo) |
| **Knowledge Layer** | ✅ | `/knowledge/remember` `/recall` `/stats` — vector memory (384d local embedder, pgvector-ready), Elephant seeded with 7 ancestral memories |
| **Observability** | ✅ | `/metrics/prometheus` — events, agents, governance, workflows in Prometheus text format · Grafana dashboard + scrape config in `deploy/grafana/` |
| **Deploy** | ✅ | `deploy/k8s/` (namespace, configmap, secret template, 2-replica deployment, redis, ingress) · `deploy/terraform/cloudflare.tf` (edge DNS as code) |
| **Persistence** | ✅ | Postgres backends (Supabase prod / Neon staging) — audit ledger + decisions replicated on seal, pgvector knowledge store; memory fallback when no `GROOVCORE_DATABASE_URL` |

> 🐘 **The long memory is online.** Ask: `GET /knowledge/recall?q=what happens when we sell the land`
> and Elephant answers from precedent — *"The mineral reefs were sold once for quick coin. Only the holes remain."*

## Persistence (the alignment layer)

Set `GROOVCORE_DATABASE_URL` and the spine gains a memory that survives reboots:

- **Schema** — `groovcore.*` on Supabase (prod) and Neon (staging): `audit_ledger`, `governance_decisions`, `agents`, `workflow_runs`, `knowledge` (pgvector, HNSW cosine index)
- **Ledger sink** — every seal persists AFTER it is hashed (hash first, persist second; a DB failure logs loudly but never unbinds a decree)
- **Knowledge** — `PgKnowledgeStore` swaps in at boot: same interface, recall runs as `<=>` cosine search in Postgres
- **Graceful degradation** — no DSN or DB down → memory backends, tests need no database

**Proven live against Neon staging:** boot connected → *"sell the eastern fields"* → `BLOCKED_BY_VETO` sealed →
`audit_ledger` holds `gov-000001` (GENESIS → `55aa299b…`) · `governance_decisions` holds the veto · 7 Elephant seeds in pgvector knowledge.

## Workflows + Edge (Phase 4)

Canonical workflows armed at boot:
- **`invoice-to-treasury`** — intake (buffalo) → royal decree (SEALED by Kgosi Tau) → NEO approval gate →
  treasury execution → archive in flame memory (kamara). Compensation steps armed: failure runs the undo chain in reverse.
- **`land-transfer`** — any land movement faces the full constitutional court. Elephant veto doesn't advise — it BINDS,
  and the workflow compensates automatically.

**Proven live:** invoice workflow parked at `awaiting_approval`, NEO approved, run `completed` end-to-end —
every step routed to the right beast. Cloudflare edge listed the live zone fleet through `/edge/zones`.

> 🔐 Cloudflare token doctrine: `GROOVCORE_CF_API_TOKEN` lives in `.env` / secrets manager only.
> The repo carries `.env.example` with empty placeholders — the token NEVER enters git.

## The Governance Pipeline (Phase 3)

Every sovereign directive passes three laws before it binds:

```
NEO directive
    │
    ▼
Law V — CONSTITUTION SUPREME      override attempt? → DENIED (audited)
    │
    ▼
Law II — ELEPHANT BEFORE IRREVERSIBLE
    │        MORTGAGES + irreversible → VETOED
    │        generational score < 40  → VETOED
    │        score < 70 or MORTGAGES  → CAUTIONED
    ▼
Law IV — KGOSI TAU SEALS THE DECREE ("By royal will, let it stand.")
    │
    ▼
AUDIT — sha256 hash-chained ledger → blockchain anchor (web3-ready)
```

**Proven live:** *"sell ancestral land"* → `BLOCKED_BY_VETO` (score 0, precedent: *"1899 — the land never came back"*) ·
*"override the constitution"* → `DENIED` · *"build school"* → `SEALED`. Ledger chain valid across all three.

## The Court (Phase 2)

Six intelligences assembled at boot — order of authority per FIVE_BEASTS_PROTOCOL:

| Agent | Kind | Holds |
|---|---|---|
| 🦁 **kgosi-tau** | sovereign | `governance:decree` `governance:command` `courage:lock` `constitution:guard` `pride:align` |
| 🐘 **elephant** | memory | `memory:recall` `memory:pattern-detect` `veto:generational` `counsel:weigh-future` `precedent:lookup` |
| 🦏 **rhino** | security | `security:enforce` `security:recover` `hellwatch:scan` `incident:respond` `tars:legal-review` |
| 🐃 **buffalo** | operations | `ops:execute` `ops:momentum-lock` `herd:coordinate` `infra:maintain` `load:carry` |
| 🐆 **cheetah** | speed | `scout:recon` `strike:fast-task` `escalate:handoff` `intel:rapid-scan` |
| 🟣 **kamara** | runtime | `temple:invoke` `emissary:dispatch` `ora:registry` `flame:memory` `voice:interface` |

Routing doctrine: a task names a **capability** — Groovcore picks the online agent with capacity
(least-loaded first). No capable agent → task is **REJECTED**, never silently dropped.
Every routing decision hits the event bus (`TaskRouted`) and the audit trail.

## Boot it
```bash
cp .env.example .env   # set JWT secret + sovereign password
pip install -r requirements.txt
python main.py         # → http://localhost:8000/docs
pytest -q              # full test suite (107 tests)
```

## Stack
FastAPI · Python 3.12 (typed) · Redis Streams · PostgreSQL (Supabase prod / Neon staging) · Docker Compose · GitHub Actions CI

## Integrates with
Alutha ARC (blockchain) · Alutha Alpha (Kgosi Tau, Elephant, Rhino, Buffalo, Cheetah) ·
Kamara Temple OS (runtime) · House of ORA (NEO, K-144, Throne, NEARO) · Cloudflare (edge) · Supabase + Neon (persistence)

## v2.0 Roadmap (per Nkhudu's Evolution Directive)
- **Wave 1 ✅** — Plugin runtime, Capability Registry, signed event envelopes
- **Wave 2** — Temple OS as independent runtime (event-bus bridge), Policy Engine, blockchain adapter layer (multi-chain anchor)
- **Wave 3** — Memory evolution (working/semantic/procedural/legal), Observability platform (replay), multi-tenancy, Sovereign SDK

---
*Letlape House of ORA Universe — Groovcore is the spine. Now the spine is a platform.*
