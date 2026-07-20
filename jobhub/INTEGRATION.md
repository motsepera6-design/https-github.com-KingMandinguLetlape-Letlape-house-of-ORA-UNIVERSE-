# 🔗 JobHub × Mandingu Network — Integration Map

How JobHub plugs into the organism. Authored in the source of truth; executed in the app repo.

---

## Live Integrations (Phase 0–1)

### 🛡️ CRYTONET v4.0 — Trust Layer (ACTIVE FOUNDATION)
| Layer | JobHub Function |
|---|---|
| Shield (L1) | Identity verification, KYC pipeline, document authenticity |
| Watch (L2) | Real-time fraud detection, scam job pattern matching, message monitoring |
| Vault (L3) | Encrypted PII storage, access logging, breach response |

### 💰 Ndlovu Pay / Paystack — Money Rail (READY)
- Subscription billing (R29–R999 plans) via Paystack → settles to Capitec
- Success-fee invoicing: placement invoice → Paystack payment request → employer pays by card/EFT
- Rail is BUILT and verified (see `/ndlovu-pay` in this repo) — wiring into app = GRAFT-level task

---

## Reserved Hooks (Phase 4+ — do not block launch)

| Module | Future Role in JobHub |
|---|---|
| Ndlovu AI Temple OS | Prime Engine matching, conversational career coach |
| NEARO Foundation | Trust/reputation layer for seekers & employers |
| ORACODE | Salary/market analytics oracle |
| OTZA Treasury | Success-fee royalty routing (ARC_RoyaltyRouter ≥30% constitutional floor) |
| AXI AFRICA | Sovereign cloud hosting (Azure + Cloudflare, Africa residency) |
| DAON Consensus | Governance votes on platform policy changes |
| Alutha ARC + OTZA contracts | Tokenized placement royalties, land/steward bounties (JobHub land jobs) |

---

## Data Sovereignty Rules (constitutional)
- All PII on SA-resident infrastructure (Supabase SA region / AXI AFRICA when live)
- POPIA: granular consent, right to deletion, encryption at rest
- No seeker data monetization. Ever.

## Secrets Registry (names only — values in Replit/host secrets)
`DATABASE_URL` · `SECRET_KEY` · `JWT_SECRET` · `PAYSTACK_SECRET_KEY` · `PAYSTACK_PUBLIC_KEY` ·
`SMTP_*` · `REDIS_URL` · `SENTRY_DSN` · `CORS_ORIGINS` · `ALLOWED_HOSTS`

---

*Integration doctrine: graft, never overwrite. Foundations here, execution in the app repo.* 🧬
