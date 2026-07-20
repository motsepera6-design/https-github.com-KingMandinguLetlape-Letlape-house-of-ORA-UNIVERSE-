// SPDX-License-Identifier: MIT
pragma solidity 0.8.24;

import {Ownable} from "@openzeppelin/contracts/access/Ownable.sol";
import {ReentrancyGuard} from "@openzeppelin/contracts/utils/ReentrancyGuard.sol";
import {AccessControl} from "@openzeppelin/contracts/access/AccessControl.sol";

/// @title ARC_RoyaltyRouter
/// @notice 5-way royalty split of incoming native-token (ETH) payments.
///         Constitutional hard rule: treasury share must always be >= 30% (3000 bps)
///         and the five shares must always sum to exactly 10000 bps.
contract ARC_RoyaltyRouter is Ownable, ReentrancyGuard, AccessControl {
    /// @notice Sovereign roles of the territory (granted to deployer at birth).
    bytes32 public constant SOVEREIGN_ROLE = keccak256("SOVEREIGN_ROLE");
    bytes32 public constant ARCHON_ROLE = keccak256("ARCHON_ROLE");
    bytes32 public constant GOVERNANCE_ROLE = keccak256("GOVERNANCE_ROLE");
    /// @notice Hellwatch — Rhino AI horn. Reports bypass attempts for judgment.
    bytes32 public constant HELLWATCH_ROLE = keccak256("HELLWATCH_ROLE");

    uint256 public constant TOTAL_BPS = 10_000;
    uint256 public constant MIN_TREASURY_BPS = 3_000; // constitutional floor: 30%

    address public treasury;
    address public creator;
    address public landSteward;
    address public communityVault;
    address public liquidityReserve;

    uint256 public treasuryBps;
    uint256 public creatorBps;
    uint256 public landStewardBps;
    uint256 public communityVaultBps;
    uint256 public liquidityReserveBps;

    event RoyaltiesDistributed(
        uint256 total,
        uint256 treasuryAmt,
        uint256 creatorAmt,
        uint256 stewardAmt,
        uint256 communityAmt,
        uint256 liquidityAmt
    );
    /// @notice Cross-module integration event, emitted on every distribution.
    event ModuleEvent(string module, string action, uint256 amount);
    /// @notice Rhino AI alarm: someone tried to route royalties around the Constitution.
    event BypassAttemptFlagged(address indexed horn, string evidence, uint256 timestamp);

    event SplitUpdated(
        uint256 treasuryBps,
        uint256 creatorBps,
        uint256 landStewardBps,
        uint256 communityVaultBps,
        uint256 liquidityReserveBps
    );

    constructor(
        address _treasury,
        address _creator,
        address _landSteward,
        address _communityVault,
        address _liquidityReserve,
        uint256 _treasuryBps,
        uint256 _creatorBps,
        uint256 _landStewardBps,
        uint256 _communityVaultBps,
        uint256 _liquidityReserveBps
    ) Ownable(msg.sender) {
        require(_treasury != address(0), "ARC: zero treasury");
        require(_creator != address(0), "ARC: zero creator");
        require(_landSteward != address(0), "ARC: zero steward");
        require(_communityVault != address(0), "ARC: zero community vault");
        require(_liquidityReserve != address(0), "ARC: zero liquidity reserve");

        treasury = _treasury;
        creator = _creator;
        landSteward = _landSteward;
        communityVault = _communityVault;
        liquidityReserve = _liquidityReserve;

        _grantRole(DEFAULT_ADMIN_ROLE, msg.sender);
        _grantRole(SOVEREIGN_ROLE, msg.sender);
        _grantRole(ARCHON_ROLE, msg.sender);
        _grantRole(GOVERNANCE_ROLE, msg.sender);
        _grantRole(HELLWATCH_ROLE, msg.sender);

        _setSplit(_treasuryBps, _creatorBps, _landStewardBps, _communityVaultBps, _liquidityReserveBps);
    }

    /// @notice Splits msg.value across the five recipients and forwards it.
    receive() external payable nonReentrant {
        _distribute(msg.value);
    }

    /// @notice Owner-only split update. Re-validates the constitutional rules.
    function updateSplit(
        uint256 _treasuryBps,
        uint256 _creatorBps,
        uint256 _landStewardBps,
        uint256 _communityVaultBps,
        uint256 _liquidityReserveBps
    ) external onlyOwner {
        _setSplit(_treasuryBps, _creatorBps, _landStewardBps, _communityVaultBps, _liquidityReserveBps);
    }

    /// @notice Hellwatch horn flags a royalty-bypass attempt for Mandingu judgment.
    function flagBypassAttempt(string calldata evidence) external onlyRole(HELLWATCH_ROLE) {
        emit BypassAttemptFlagged(msg.sender, evidence, block.timestamp);
    }

    function _setSplit(
        uint256 _treasuryBps,
        uint256 _creatorBps,
        uint256 _landStewardBps,
        uint256 _communityVaultBps,
        uint256 _liquidityReserveBps
    ) internal {
        require(_treasuryBps >= MIN_TREASURY_BPS, "ARC: treasury share below 30%");
        require(
            _treasuryBps + _creatorBps + _landStewardBps + _communityVaultBps + _liquidityReserveBps == TOTAL_BPS,
            "ARC: shares must sum to 10000"
        );

        treasuryBps = _treasuryBps;
        creatorBps = _creatorBps;
        landStewardBps = _landStewardBps;
        communityVaultBps = _communityVaultBps;
        liquidityReserveBps = _liquidityReserveBps;

        emit SplitUpdated(_treasuryBps, _creatorBps, _landStewardBps, _communityVaultBps, _liquidityReserveBps);
    }

    function _distribute(uint256 amount) internal {
        uint256 treasuryAmt = (amount * treasuryBps) / TOTAL_BPS;
        uint256 creatorAmt = (amount * creatorBps) / TOTAL_BPS;
        uint256 stewardAmt = (amount * landStewardBps) / TOTAL_BPS;
        uint256 communityAmt = (amount * communityVaultBps) / TOTAL_BPS;
        // Liquidity reserve receives the remainder so no dust is ever locked in the router.
        uint256 liquidityAmt = amount - treasuryAmt - creatorAmt - stewardAmt - communityAmt;

        _forward(treasury, treasuryAmt);
        _forward(creator, creatorAmt);
        _forward(landSteward, stewardAmt);
        _forward(communityVault, communityAmt);
        _forward(liquidityReserve, liquidityAmt);

        emit RoyaltiesDistributed(amount, treasuryAmt, creatorAmt, stewardAmt, communityAmt, liquidityAmt);
        emit ModuleEvent("ARC_RoyaltyRouter", "distribute", amount);
    }

    function _forward(address to, uint256 amt) internal {
        if (amt == 0) return;
        (bool ok, ) = to.call{value: amt}("");
        require(ok, "ARC: forward failed");
    }
}
