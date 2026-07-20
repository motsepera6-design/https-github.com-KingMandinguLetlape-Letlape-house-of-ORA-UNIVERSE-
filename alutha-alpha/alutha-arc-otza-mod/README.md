# ⛓️ Alutha ARC + OTZA Module — v2 (Rhino-grade)

Four hardened Solidity contracts — the economic and sovereignty layer of Alutha Alpha.
**52/52 tests passing** · solc 0.8.24 · OpenZeppelin 5.1.0 · Hardhat ^2.22.18

## Contracts
| Contract | Powers | Constitutional Rule |
|---|---|---|
| `ARC_RoyaltyRouter.sol` | 5-way split · Sovereign/Archon/Governance/Hellwatch roles · `flagBypassAttempt()` | Treasury **≥ 30%**, shares sum = 100% |
| `OTZA_ERC20.sol` | `hellwatchPause()` · large-transfer flagging (≥100k) · staking = voting power | **1B hard cap** |
| `LandDeed721.sol` | ERC-2981 · soulbound option (`setSoulbound`) · digital asset mapping · Archon authority | Soulbound by default |
| `MineralShare1155.sol` | ERC-2981 royalty integration · pool caps · oracle pricing | Oracle-gated |

## Run
```bash
npm ci
npx hardhat compile   # 42 files
npx hardhat test      # 52 passing (44 v1 constitutional + 8 v2 Rhino-grade)
npx hardhat run scripts/deploy.js --network hardhat
```

## Deploy order
Router → OTZA → LandDeed → MineralShare (see `scripts/deploy.js`).
In production deployment: grant `HELLWATCH_ROLE` to the Rhino AI service account,
`ARCHON_ROLE` to the land authority, and set royalty receivers to the ARC_RoyaltyRouter address.

## Roles map (who holds what)
- **Sovereign** — deployer/founder. Supreme on-chain authority.
- **Archon** — land authority. Mints deeds, assigns digital assets.
- **Governance** — DAON consensus body. Constitutional oversight.
- **Hellwatch** — Rhino AI. Emergency pause + bypass/transfer flagging. Never mints, never moves funds.

*The Rhino watches these contracts. The Constitution watches the Rhino.* 🦏
