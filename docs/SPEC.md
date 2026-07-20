# SPEC.md — Alutha Alpha ARC + OTZA Module

## Goal
Hardhat project `alutha-arc-otza-mod` with 4 smart contracts + full test suite.
`npx hardhat compile` and `npx hardhat test` both pass green.

## Stack
- Hardhat ^2.22.18, ethers v6, @nomicfoundation/hardhat-toolbox ^5.0.0
- @openzeppelin/contracts 5.1.0 (pinned: OZ >= 5.2 needs solc >= 0.8.25)
- Solidity 0.8.24, optimizer 200 runs

## Contracts

### 1. ARC_RoyaltyRouter.sol
5-way royalty split of incoming native-token payments.
- Recipients: treasury, creator, landSteward, communityVault, liquidityReserve
- Shares in basis points (10000 = 100%). HARD RULE: treasury >= 3000 bps (30%). Sum == 10000.
- receive() splits and forwards. updateSplit() onlyOwner, re-validates rules.
- Events: RoyaltiesDistributed + ModuleEvent (cross-module integration).
- Ownable + ReentrancyGuard. Forward via call, revert on failure.

### 2. OTZA_ERC20.sol
- "OTZA", 18 decimals. MAX_SUPPLY = 1,000,000,000 * 1e18.
- Roles: MINTER_ROLE, PAUSER_ROLE. mint capped. pause blocks transfers.
- Staking: stake/unstake/stakedBalance/votingPower (== staked).

### 3. LandDeed721.sol
Soulbound land deed NFTs.
- Roles: MINTER_ROLE, STEWARD_ROLE, COMPLIANCE_ROLE.
- mintDeed(to, parcelId, region, uri). Soulbound: transfers + approvals blocked.
- assignSteward, updateReputation (floored at 0), flagViolation (-10 rep).

### 4. MineralShare1155.sol
Pool-based mineral rights.
- Roles: MINTER_ROLE, BURNER_ROLE, ORACLE_ROLE.
- createPool, mintShare (pool cap), burnShare, updatePrice (oracle, PriceUpdated event).

## Acceptance (MET)
- compile: 40 Solidity files, 0 errors
- test: 44 passing, 0 failing
- deploy smoke: 1 ETH routed, treasury received exactly 0.3 ETH (30%)
