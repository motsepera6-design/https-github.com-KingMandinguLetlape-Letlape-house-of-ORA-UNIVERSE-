// SPDX-License-Identifier: MIT
pragma solidity 0.8.24;

import {ERC1155} from "@openzeppelin/contracts/token/ERC1155/ERC1155.sol";
import {AccessControl} from "@openzeppelin/contracts/access/AccessControl.sol";
import {ERC2981} from "@openzeppelin/contracts/token/common/ERC2981.sol";

/// @title MineralShare1155
/// @notice Pool-based mineral rights shares. Each pool has a hard maxSupply and an
///         oracle-maintained USD price. Mint/burn/price actions are role-gated.
///         ERC-2981 royalties integrated for sovereign revenue on secondary flows.
contract MineralShare1155 is ERC1155, AccessControl, ERC2981 {
    bytes32 public constant MINTER_ROLE = keccak256("MINTER_ROLE");
    bytes32 public constant BURNER_ROLE = keccak256("BURNER_ROLE");
    bytes32 public constant ORACLE_ROLE = keccak256("ORACLE_ROLE");

    struct Pool {
        string name;
        uint256 maxSupply;
        uint256 mintedSupply;
        uint256 priceUsd;
        bool active;
        bool exists;
    }

    mapping(uint256 => Pool) private _pools;

    event PoolCreated(uint256 indexed poolId, string name, uint256 maxSupply);
    event PriceUpdated(uint256 indexed poolId, uint256 priceUsd, uint256 timestamp);

    constructor(address admin, string memory uri_) ERC1155(uri_) {
        require(admin != address(0), "MineralShare: zero admin");
        _grantRole(DEFAULT_ADMIN_ROLE, admin);
        _grantRole(MINTER_ROLE, admin);
        _grantRole(BURNER_ROLE, admin);
        // Royalty integration: 5% default to the admin treasury (ARC router in deployment).
        _setDefaultRoyalty(admin, 500);
    }

    /// @notice Update the default royalty (admin only).
    function setDefaultRoyalty(address receiver, uint96 feeBps) external onlyRole(DEFAULT_ADMIN_ROLE) {
        _setDefaultRoyalty(receiver, feeBps);
    }

    /// @notice Create a new mineral rights pool (admin only).
    function createPool(uint256 poolId, string memory name, uint256 maxSupply)
        external
        onlyRole(DEFAULT_ADMIN_ROLE)
    {
        require(!_pools[poolId].exists, "MineralShare: pool already exists");
        require(maxSupply > 0, "MineralShare: zero max supply");
        _pools[poolId] = Pool({
            name: name,
            maxSupply: maxSupply,
            mintedSupply: 0,
            priceUsd: 0,
            active: true,
            exists: true
        });
        emit PoolCreated(poolId, name, maxSupply);
    }

    /// @notice Mint shares in a pool, respecting the pool's maxSupply.
    function mintShare(address to, uint256 poolId, uint256 amount) external onlyRole(MINTER_ROLE) {
        Pool storage pool = _pools[poolId];
        require(pool.exists, "MineralShare: pool does not exist");
        require(pool.active, "MineralShare: pool inactive");
        require(amount > 0, "MineralShare: zero amount");
        require(pool.mintedSupply + amount <= pool.maxSupply, "MineralShare: exceeds pool max supply");
        pool.mintedSupply += amount;
        _mint(to, poolId, amount, "");
    }

    /// @notice Burn shares from a holder (BURNER_ROLE).
    function burnShare(address from, uint256 poolId, uint256 amount) external onlyRole(BURNER_ROLE) {
        Pool storage pool = _pools[poolId];
        require(pool.exists, "MineralShare: pool does not exist");
        require(amount > 0, "MineralShare: zero amount");
        require(pool.mintedSupply >= amount, "MineralShare: burn exceeds minted supply");
        pool.mintedSupply -= amount;
        _burn(from, poolId, amount);
    }

    /// @notice Oracle-gated pool price update.
    function updatePrice(uint256 poolId, uint256 priceUsd) external onlyRole(ORACLE_ROLE) {
        Pool storage pool = _pools[poolId];
        require(pool.exists, "MineralShare: pool does not exist");
        pool.priceUsd = priceUsd;
        emit PriceUpdated(poolId, priceUsd, block.timestamp);
    }

    /// @notice Activate/deactivate a pool (admin only).
    function setPoolActive(uint256 poolId, bool active) external onlyRole(DEFAULT_ADMIN_ROLE) {
        Pool storage pool = _pools[poolId];
        require(pool.exists, "MineralShare: pool does not exist");
        pool.active = active;
    }

    function getPool(uint256 poolId)
        external
        view
        returns (string memory name, uint256 maxSupply, uint256 mintedSupply, uint256 priceUsd, bool active)
    {
        Pool storage pool = _pools[poolId];
        require(pool.exists, "MineralShare: pool does not exist");
        return (pool.name, pool.maxSupply, pool.mintedSupply, pool.priceUsd, pool.active);
    }

    function supportsInterface(bytes4 interfaceId) public view override(ERC1155, AccessControl, ERC2981) returns (bool) {
        return super.supportsInterface(interfaceId);
    }
}
