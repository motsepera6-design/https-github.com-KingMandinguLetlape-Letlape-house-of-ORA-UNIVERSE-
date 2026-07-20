// SPDX-License-Identifier: MIT
pragma solidity 0.8.24;

import {ERC20} from "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import {ERC20Pausable} from "@openzeppelin/contracts/token/ERC20/extensions/ERC20Pausable.sol";
import {AccessControl} from "@openzeppelin/contracts/access/AccessControl.sol";

/// @title OTZA_ERC20
/// @notice OTZA utility/governance token. Hard-capped at 1,000,000,000 tokens (18 decimals).
///         Supports role-gated minting, pausing, and staking (staked balance == voting power).
contract OTZA_ERC20 is ERC20, ERC20Pausable, AccessControl {
    bytes32 public constant MINTER_ROLE = keccak256("MINTER_ROLE");
    bytes32 public constant PAUSER_ROLE = keccak256("PAUSER_ROLE");
    /// @notice Hellwatch — Rhino AI enforcement horn. Can emergency-pause the token.
    bytes32 public constant HELLWATCH_ROLE = keccak256("HELLWATCH_ROLE");

    /// @notice Transfers at or above this size are flagged for Hellwatch review.
    uint256 public constant LARGE_TRANSFER_THRESHOLD = 100_000 * 1e18;

    event LargeTransferFlagged(address indexed from, address indexed to, uint256 value, uint256 timestamp);
    event HellwatchPause(address indexed horn, string reason);

    uint256 public constant MAX_SUPPLY = 1_000_000_000 * 1e18;

    mapping(address => uint256) private _staked;

    event Staked(address indexed account, uint256 amount);
    event Unstaked(address indexed account, uint256 amount);

    constructor(address admin) ERC20("OTZA", "OTZA") {
        require(admin != address(0), "OTZA: zero admin");
        _grantRole(DEFAULT_ADMIN_ROLE, admin);
        _grantRole(MINTER_ROLE, admin);
        _grantRole(PAUSER_ROLE, admin);
    }

    /// @notice Mint new tokens. Enforces the 1B max-supply constitutional cap.
    function mint(address to, uint256 amount) external onlyRole(MINTER_ROLE) {
        require(totalSupply() + amount <= MAX_SUPPLY, "OTZA: max supply exceeded");
        _mint(to, amount);
    }

    function pause() external onlyRole(PAUSER_ROLE) {
        _pause();
    }

    function unpause() external onlyRole(PAUSER_ROLE) {
        _unpause();
    }

    /// @notice Rhino AI emergency brake. The horn decides, the land obeys.
    function hellwatchPause(string calldata reason) external onlyRole(HELLWATCH_ROLE) {
        _pause();
        emit HellwatchPause(msg.sender, reason);
    }

    /// @notice Stake tokens; they are held by this contract and counted as voting power.
    function stake(uint256 amount) external {
        require(amount > 0, "OTZA: zero stake");
        _transfer(msg.sender, address(this), amount);
        _staked[msg.sender] += amount;
        emit Staked(msg.sender, amount);
    }

    /// @notice Unstake previously staked tokens.
    function unstake(uint256 amount) external {
        require(amount > 0, "OTZA: zero unstake");
        require(_staked[msg.sender] >= amount, "OTZA: insufficient staked balance");
        _staked[msg.sender] -= amount;
        _transfer(address(this), msg.sender, amount);
        emit Unstaked(msg.sender, amount);
    }

    function stakedBalance(address account) external view returns (uint256) {
        return _staked[account];
    }

    /// @notice Voting power equals staked balance.
    function votingPower(address account) external view returns (uint256) {
        return _staked[account];
    }

    function _update(address from, address to, uint256 value) internal override(ERC20, ERC20Pausable) {
        super._update(from, to, value);
        // Deep Scent: flag large movements (mints/burns excluded — the horn watches transfers).
        if (from != address(0) && to != address(0) && value >= LARGE_TRANSFER_THRESHOLD) {
            emit LargeTransferFlagged(from, to, value, block.timestamp);
        }
    }
}
