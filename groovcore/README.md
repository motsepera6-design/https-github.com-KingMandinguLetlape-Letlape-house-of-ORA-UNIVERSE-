# ⚙️ GROOVCORE v1.0 — Sovereign Operating Core

> Groovcore is NOT another AI assistant. It is the enterprise orchestration core of the
> Letlape House of ORA Universe. **Every request flows through Groovcore. Nothing bypasses Groovcore.**

## Phases 1–3 — Online ✅

| Module | Status | Exposes |
|---|---|---|
| **Identity Service** | ✅ | `/auth/login` `/users` `/roles` `/tokens/verify` — JWT, RBAC (NEO/COUNCIL/AGENT/EXTERNAL), API keys |
| **Event Bus** | ✅ | Canonical events (`AgentStarted`, `DecisionApproved`, `DecisionVetoed`, `TreasuryExecuted`, `RegistryUpdated`, `ContractDeployed`, `WorkflowCompleted`) — Redis Streams in prod, in-memory in dev |
| **Monitoring** | ✅ | `/health` `/metrics` `/audit/events` — structured JSON logs, Grafana-ready |
| **Secrets Manager** | ✅ | Vault abstraction — env backend + Azure Key Vault adapter, rotation support |
| **Agent Orchestrator** | ✅ | `/agents` `/tasks` — registry, discovery, heartbeat/health, lifecycle, least-loaded task routing |
| **Governance Gateway** | ✅ | `/governance/directives` `/decisions` `/constitution` `/ledger` — NEO → Kgosi Tau → Elephant veto → hash-chained audit → blockchain anchor |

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
pytest -q              # full test suite (46 tests)
```

## Stack
FastAPI · Python 3.12 (typed) · Redis Streams · PostgreSQL · Docker Compose · GitHub Actions CI

## Integrates with
Alutha ARC (blockchain) · Alutha Alpha (Kgosi Tau, Elephant, Rhino, Buffalo, Cheetah) ·
Kamara Temple OS (runtime) · House of ORA (NEO, K-144, Throne, NEARO)

---
*Letlape House of ORA Universe — Groovcore is the spine.*
