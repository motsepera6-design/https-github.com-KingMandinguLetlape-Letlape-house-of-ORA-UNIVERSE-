# ⚙️ GROOVCORE v1.0 — Sovereign Operating Core

> Groovcore is NOT another AI assistant. It is the enterprise orchestration core of the
> Letlape House of ORA Universe. **Every request flows through Groovcore. Nothing bypasses Groovcore.**

## Phase 1 — Online ✅

| Module | Status | Exposes |
|---|---|---|
| **Identity Service** | ✅ | `/auth/login` `/users` `/roles` `/tokens/verify` — JWT, RBAC (NEO/COUNCIL/AGENT/EXTERNAL), API keys |
| **Event Bus** | ✅ | Canonical events (`AgentStarted`, `DecisionApproved`, `DecisionVetoed`, `TreasuryExecuted`, `RegistryUpdated`, `ContractDeployed`, `WorkflowCompleted`) — Redis Streams in prod, in-memory in dev |
| **Monitoring** | ✅ | `/health` `/metrics` `/audit/events` — structured JSON logs, Grafana-ready |
| **Secrets Manager** | ✅ | Vault abstraction — env backend + Azure Key Vault adapter, rotation support |

## Boot it
```bash
cp .env.example .env   # set JWT secret + sovereign password
pip install -r requirements.txt
python main.py         # → http://localhost:8000/docs
pytest -q              # full test suite
```

## Stack
FastAPI · Python 3.12 (typed) · Redis Streams · PostgreSQL · Docker Compose · GitHub Actions CI

## Integrates with
Alutha ARC (blockchain) · Alutha Alpha (Kgosi Tau, Elephant, Rhino, Buffalo, Cheetah) ·
Kamara Temple OS (runtime) · House of ORA (NEO, K-144, Throne, NEARO)

---
*Letlape House of ORA Universe — Groovcore is the spine.*
