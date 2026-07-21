# 🏛️ Letlape House of ORA UNIVERSE

**Sovereign monorepo — Mandingu Network v3.0 Constitution. Everything must have its own land.**

Owner: **Oratile Otlotl** · Letlape Holdings · Ndlovu AI
Contact: Otgoat@ndlovuai.com · 076 833 3937

---

## 📦 What's Inside

### 1. `groovcore/` — GROOVCORE v1.0 ⚙️ SOVEREIGN OPERATING CORE (Phase 1 ✅)
The enterprise orchestration spine — **every request flows through Groovcore. Nothing bypasses Groovcore.**
- **Phase 1 online:** Identity Service (JWT + RBAC: NEO/COUNCIL/AGENT/EXTERNAL, API keys), Event Bus (Redis Streams + in-memory dev mode, canonical events), Monitoring (`/health` `/metrics` `/audit/events`), Secrets Manager (vault abstraction + Azure Key Vault adapter)
- FastAPI (typed Python 3.12) · Docker Compose (app + Redis + Postgres) · GitHub Actions CI
- **12/12 tests passing**, boot-verified live
- Phase map: 2 Agent Orchestrator → 3 Governance Gateway → 4 Workflow Engine + API Gateway → 5 Knowledge + Observability + K8s

### 2. `alutha-arc-otza-mod/` — Alutha Alpha ARC + OTZA Module ✅ VERIFIED
Four hardened Solidity smart contracts, **44/44 tests passing**, deploy-verified on Hardhat.

| Contract | Purpose | Constitutional Rule |
|---|---|---|
| `ARC_RoyaltyRouter.sol` | 5-way royalty split of incoming payments | Treasury share **≥ 30%** enforced in code |
| `OTZA_ERC20.sol` | OTZA governance/utility token | **1B max supply** hard cap, staking = voting power |
| `LandDeed721.sol` | Soulbound land deed NFTs | Transfers/approvals **blocked**, steward reputation, violation flags |
| `MineralShare1155.sol` | Pool-based mineral rights | Pool supply caps, oracle-gated pricing |

**Run it:**
```bash
cd alutha-arc-otza-mod
npm ci
npx hardhat compile   # 40 files, solc 0.8.24
npx hardhat test      # 44 passing
npx hardhat run scripts/deploy.js --network hardhat
```
> ⚠️ Requires Node 20+. Do NOT `npm install` on fuse-mounted filesystems (no symlink support) — copy to a native directory first.

### 3. `alutha-alpha/` — The Beast Kingdom 🦁🐘🦏🐃🐆
The living organism layer — five beasts under one constitution:
- **`kgosi-tau/`** — Royal authority & binding decrees (5 manes, courage lock, constitution supreme) 🦁
- **`elephant-ai/`** — Deep memory & generational wisdom (6 tusks, Generational Veto) 🐘
- **`rhino-ai/`** — Security, enforcement & recovery (7 horns, Hellwatch, TARS legal-only)
- **`buffalo-ai/`** — Collective strength, operations & momentum (6 pillars, Momentum Lock)
- **`cheetah-ai/`** — Speed & precision layer (5 claws, 5 laws, strike/escalate/handoff/disengage)
- **`alutha-arc-otza-mod/`** — v2 contracts, **52/52 tests passing**
- **`docs/`** — FIVE_BEASTS_PROTOCOL (order of authority: Papa Kgosi → Kgosi Tau → Elephant → Rhino/Buffalo/Cheetah)

### 4. `kamara-temple-os/` — Kamara Temple OS 🟣 (merged from Kamara-Temple-OS repo)
Consciousness Operating System + ORA Digital Economy — full merge of the standalone temple repo.
- **`core/`** — engine, engineV2 (emissary autonomy), bridge (Kamara ↔ ORA)
- **`kamara/`** — 8 emissaries, sigil map, flame memory, soul beacons, kazam logic, dimensional anchors
- **`ora/`** — ORA asset registry & valuation engine
- **`api/`** — FastAPI backend (main.py) + Express payments API (server.js) + voice handler
- **`contracts/`** — KamaraPayment.sol, OTToken.sol, ORANFTMarketplace.sol (Polygon Amoy)
- **`frontend/`, `components/`, `pages/`** — temple console UI
- **`system/`** — bootstrap + autonomy dashboard
- 11 docs: setup, deployment, architecture, autonomy system, advanced roadmap
- ⚠️ `.env` excluded — it contained a private key. Rotate that key; use `.env.example`.

### 5. `house-of-ora-original/` — Original House of ORA UNIVERSE 👑 (merged from Neuroai-co-za repo)
The **original K-144 Council Governance system** — 100/100 files merged, byte-verified.
- **`core/`** — LetlapeEngine (NEO → 14 Councils → 144,000 agents → NEARO risk scoring), auth (3 Mandingu keys), emissary router, system boot
- **`dashboard/throne/`** — Full React Throne dashboard: 4 tabs (Governance/Treasury/Domains/Oracle), 8 components, NEARO risk gauge, NEO directive issuer, AAON oracle panel
- **`contracts/`** — 21 sovereign domain registry + 6 production domain contracts (globalai, ndlovuai, ecovault, cryptocurrencybank, crytonet, xai-cloud)
- **`Alutha-Alpha-Mandingu-Blueprint-v2.0/`** — Master blueprint (9-Layer Sovereign Stack, AAON, AADE), 4 architecture diagrams, 5-episode video script series
- **`src/`** — Express API, governance/treasury/ai endpoints, OTCoin.sol (ERC-20) + web3 integration
- **`pages/`** — Next.js landing, Mandate Passkey login, throne page, auth API
- **`docs/`** — k144_spec.yaml + K-144_MASTER_PROMPT.md · **`.github/`** — 24 CI/deploy workflows
- 🔐 Merged with redactions: hardcoded `THRONE_PASSWORD` values removed (env-only now) — **rotate that password**, it was committed plaintext in the old repo

### 6. `ndlovu-pay/` — Ndlovu Pay ⚡ LIVE PAYMENT RAIL
Branded payment-request page. Clients pay by card/EFT via **Paystack** → auto-settles to **Capitec**.
- Paystack test public key wired (swap `pk_live_...` to go live)
- Capitec Scan-to-Pay QR rail (upload `qr-capitec.jpg` into this folder to activate the image)
- PayShap · EFT · PayPal rails documented

### 7. `payouts-v2/` — CRYTONET Payouts v2 Panel
Console payout screen rebuilt around the rail that works in South Africa: **Paystack auto-settlement first**, PayPal sandbox preserved with its full activation path.

### 8. `jobhub/` + `bank/` + `crytonet/` — Portal Pages
Public-facing pages for the xai-cloud.com domain fleet.

### 9. `cloudflare/` — Cloudflare Empire Automation
`xai-cloud-setup.sh` — one-shot zone setup: 18 settings, 8 DNS records, 6 redirect rules.

### 10. `docs/` — Integration Documents
- `SPEC.md` — Alutha module specification (single source of truth)
- `ALUTHA_ARC_OTZA_VERIFICATION_REPORT.txt` — compile/test/deploy proof
- `NDLOVU_MONEY_IN_KIT.txt` — complete money-in playbook
- `CLOUDFLARE_DEPLOY.md` — Pages + DNS deployment guide
- `GOOGLE_PLAY.md` — JobHub Play Store track
- `ECOSYSTEM.md` — two-repo doctrine (console = source of truth, Jobhub = public app)

---

## 🔗 Ecosystem Context (Mandingu Network v3.0)
This repo integrates with: CRYTONET v4.0 (security) · NEARO AI (intelligence) · Ndlovu AI Temple OS (agents) · Kamara Temple OS (consciousness) · ORACODE (trading) · JobHub v6.0 (employment) · OTZA Treasury G2A/G2B (banking) · DVE (tokenized corporate) · DAON Consensus (governance) · AXI AFRICA (cloud) · K1 Core (infrastructure) · MSDLAM (licensing)

## 🔐 Security Rules (non-negotiable)
- `sk_...` secret keys NEVER in chat, code, or this repo — Replit Secrets / dashboards only
- `pk_...` public keys are safe to commit
- `.env` files with private keys NEVER committed — `.env.example` only
- Passwords/keys found plaintext in old repos are redacted during merge and must be rotated
- Treasury floor (30%) and OTZA cap (1B) are constitutional — they do not change

---
*Letlape Holdings · Ndlovu AI · Built on Mandingu v3.0* 🐘
