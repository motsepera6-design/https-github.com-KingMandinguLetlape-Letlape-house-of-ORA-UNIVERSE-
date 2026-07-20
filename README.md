# 🏛️ Letlape House of ORA UNIVERSE

**Sovereign monorepo — Mandingu Network v3.0 Constitution. Everything must have its own land.**

Owner: **Oratile Otlotl** · Letlape Holdings · Ndlovu AI
Contact: Otgoat@ndlovuai.com · 076 833 3937

---

## 📦 What's Inside

### 1. `alutha-arc-otza-mod/` — Alutha Alpha ARC + OTZA Module ✅ VERIFIED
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

### 2. `ndlovu-pay/` — Ndlovu Pay ⚡ LIVE PAYMENT RAIL
Branded payment-request page. Clients pay by card/EFT via **Paystack** → auto-settles to **Capitec**.
- Paystack test public key wired (swap `pk_live_...` to go live)
- Capitec Scan-to-Pay QR rail (upload `qr-capitec.jpg` into this folder to activate the image)
- PayShap · EFT · PayPal rails documented

### 3. `payouts-v2/` — CRYTONET Payouts v2 Panel
Console payout screen rebuilt around the rail that works in South Africa: **Paystack auto-settlement first**, PayPal sandbox preserved with its full activation path.

### 4. `docs/` — Integration Documents
- `SPEC.md` — Alutha module specification (single source of truth)
- `ALUTHA_ARC_OTZA_VERIFICATION_REPORT.txt` — compile/test/deploy proof, verbatim outputs
- `NDLOVU_MONEY_IN_KIT.txt` — complete money-in playbook: rails, offers, invoice template, execution order

---

## 🔗 Ecosystem Context (Mandingu Network v3.0)
This repo integrates with: CRYTONET v4.0 (security) · NEARO AI (intelligence) · Ndlovu AI Temple OS (agents) · ORACODE (trading) · JobHub v6.0 (employment) · OTZA Treasury G2A/G2B (banking) · DVE (tokenized corporate) · DAON Consensus (governance) · AXI AFRICA (cloud) · K1 Core (infrastructure) · MSDLAM (licensing)

## 🔐 Security Rules (non-negotiable)
- `sk_...` secret keys NEVER in chat, code, or this repo — Replit Secrets / dashboards only
- `pk_...` public keys are safe to commit
- Treasury floor (30%) and OTZA cap (1B) are constitutional — they do not change

---
*Letlape Holdings · Ndlovu AI · Built on Mandingu v3.0* 🐘
