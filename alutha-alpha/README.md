# 🦏 ALUTHA ALPHA — Sovereign Infrastructure Monorepo

**Rhino AI guards the land. ARC + OTZA owns the land. The Constitution rules both.**

Alutha Alpha is sovereign digital infrastructure for the Mandingu Network v3.0,
built on one philosophy: **"Everything must have its own land."**

---

## The Two Pillars

### 🦏 `rhino-ai/` — The Living Security Organism (Hellwatch + TARS)
TypeScript organism that protects the territory like a real African rhino:
thick-skinned, territorial, decisive charge, sharp horn, deep senses, ancient resilience.

- **The Seven Horns:** Neo Sentinel (eyes) · Nearo Oracle (foresight) ·
  Mandingu Guardian (constitutional judgment) · Hell Warden (the jail) ·
  Khensi Auditor (treasury counting) · Khumo Vault Keeper (deep vaults) ·
  Resego Messenger (the call that travels the land)
- **The Charge** — `rhino.charge(target, reason)` coordinates horns under
  constitutional judgment before any strike
- **Deep Scent** — anomaly threshold escalates to RED MODE
- **TARS** — Tactical Asset Recovery Service: **official legal channels ONLY**
  (court orders, bank disputes, registrar UDRP/ADR, platform appeals, law enforcement).
  Every request requires a `legalBasis`. Unauthorized recovery is refused. Article IV stands.

```bash
cd rhino-ai
npm install
npm run smoke      # build + boot + full demonstration
```

### ⛓️ `alutha-arc-otza-mod/` — Economic & Sovereignty Layer (v2, verified)
Four hardened Solidity contracts. **52/52 tests passing** (solc 0.8.24, OZ 5.1.0).

| Contract | v2 Powers | Constitutional Rule |
|---|---|---|
| `ARC_RoyaltyRouter.sol` | Sovereign/Archon/Governance/Hellwatch roles · `flagBypassAttempt()` | Treasury **≥ 30%** — enforced in code |
| `OTZA_ERC20.sol` | `hellwatchPause()` · large-transfer flagging (≥100k OTZA) | **1B hard cap** |
| `LandDeed721.sol` | ERC-2981 royalties · soulbound option · digital asset mapping · Archon authority | Deeds soulbound by default |
| `MineralShare1155.sol` | ERC-2981 royalty integration · pool caps | Oracle-gated pricing |

```bash
cd alutha-arc-otza-mod
npm ci
npx hardhat compile   # 42 files
npx hardhat test      # 52 passing
npx hardhat run scripts/deploy.js --network hardhat
```

---

## Hard Constitutional Rules (immutable)
1. **Article I** — Everything must have its own land.
2. **Article II** — The Treasury floor is 30%. It does not bend.
3. **Article III** — The Constitution is supreme over every agent.
4. **Article IV** — Recovery walks only through official legal channels.

## Docker
```bash
docker compose up --build   # boots the Rhino
```

## The Rhino Nature
The Rhino does not panic, does not trespass, and does not forget.
It patrols, it smells, it judges — and when the Constitution demands, it charges.

*Letlape Holdings · Ndlovu AI · Mandingu Network v3.0* 🐘
