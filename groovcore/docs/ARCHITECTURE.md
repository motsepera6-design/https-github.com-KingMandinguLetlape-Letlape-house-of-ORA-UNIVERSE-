# GROOVCORE v1.0 — Architecture

> Every request inside the ORA Universe flows through Groovcore. Nothing bypasses Groovcore.

## Phases 1–2 (this build)

```
                    ┌─────────────────────────────────────────┐
                    │              GROOVCORE CORE             │
                    │  FastAPI · strict typing · OpenAPI      │
                    └───────────────┬─────────────────────────┘
        ┌───────────────────────────┼───────────────────────────┐
        │                           │                           │
┌───────▼────────┐        ┌─────────▼─────────┐       ┌─────────▼────────┐
│    IDENTITY    │        │     EVENT BUS     │       │   MONITORING     │
│ JWT · RBAC     │        │ Redis Streams /   │       │ health · metrics │
│ API keys · SSO │        │ in-memory (dev)   │       │ audit trail      │
│ NEO>COUNCIL>   │        │ canonical events  │       │ Grafana-ready    │
│ AGENT>EXTERNAL │        └───────────────────┘       └──────────────────┘
└────────────────┘
        │
┌───────▼────────┐     ┌──────────────────────────────────────────┐
│ SECRETS MGR    │     │           AGENT ORCHESTRATOR             │
│ env · Azure KV │     │  registry · heartbeat · least-loaded     │
└────────────────┘     │  routing · lifecycle (FIVE_BEASTS court) │
                       └──────────────────────────────────────────┘
```

## Phase map
1. **Phase 1 ✅** — Core, Identity, Event Bus, Monitoring, Secrets, Docker, CI
2. **Phase 2 ✅** — Agent Orchestrator (Kgosi Tau, Elephant, Rhino, Buffalo, Cheetah, Kamara)
3. **Phase 3** — Governance Gateway (NEO → Kgosi Tau → Elephant veto → audit → blockchain)
4. **Phase 4** — Workflow Engine (DAG, approvals, compensation) + API Gateway
5. **Phase 5** — Knowledge Layer (vector memory), Observability (Grafana), K8s, IaC

## Doctrine
- Modules communicate through events only — never tight coupling
- No secrets in the repo — vault abstraction only
- Roles follow Mandingu hierarchy: NEO → COUNCIL → AGENT → EXTERNAL
