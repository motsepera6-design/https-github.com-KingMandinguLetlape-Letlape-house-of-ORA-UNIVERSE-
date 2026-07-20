// SPDX-License-Identifier: MIT
pragma solidity 0.8.24;

import {ERC721} from "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import {IERC721} from "@openzeppelin/contracts/token/ERC721/IERC721.sol";
import {ERC721URIStorage} from "@openzeppelin/contracts/token/ERC721/extensions/ERC721URIStorage.sol";
import {Ownable} from "@openzeppelin/contracts/access/Ownable.sol";
import {AccessControl} from "@openzeppelin/contracts/access/AccessControl.sol";
import {ERC2981} from "@openzeppelin/contracts/token/common/ERC2981.sol";

/// @title LandDeed721
/// @notice Soulbound land deed NFTs for the Mandingu Network. Deeds are soulbound by
///         default; the owner may release a deed for lawful transfer. ERC-2981 royalties
///         integrated. Digital assets can be assigned to deeds by the Archon.
contract LandDeed721 is ERC721, ERC721URIStorage, Ownable, AccessControl, ERC2981 {
    bytes32 public constant MINTER_ROLE = keccak256("MINTER_ROLE");
    /// @notice Archon — sovereign land authority. Holds minting power in deployment.
    bytes32 public constant ARCHON_ROLE = keccak256("ARCHON_ROLE");
    bytes32 public constant STEWARD_ROLE = keccak256("STEWARD_ROLE");
    bytes32 public constant COMPLIANCE_ROLE = keccak256("COMPLIANCE_ROLE");

    uint256 public constant VIOLATION_REPUTATION_PENALTY = 10;

    struct Deed {
        string parcelId;
        string region;
        address steward;
        uint256 reputation;
        uint256 violationCount;
        bool active;
    }

    uint256 private _nextTokenId;
    mapping(uint256 => Deed) private _deeds;
    /// @notice Per-deed soulbound switch. Default: soulbound (the land stays with its owner).
    mapping(uint256 => bool) private _soulbound;
    /// @notice Digital asset assigned to a deed (domain, contract, vault reference).
    mapping(uint256 => string) private _digitalAssets;

    event DeedMinted(uint256 indexed tokenId, address indexed to, string parcelId, string region);
    event StewardAssigned(uint256 indexed tokenId, address indexed steward);
    event ReputationUpdated(uint256 indexed tokenId, uint256 newReputation);
    event ViolationFlagged(uint256 indexed tokenId, string reason, uint256 count);
    event SoulboundSet(uint256 indexed tokenId, bool soulbound);
    event DigitalAssetAssigned(uint256 indexed tokenId, string assetRef);

    constructor(address admin) ERC721("Alutha Land Deed", "DEED") Ownable(admin) {
        require(admin != address(0), "LandDeed: zero admin");
        _grantRole(DEFAULT_ADMIN_ROLE, admin);
        _grantRole(MINTER_ROLE, admin);
        _grantRole(ARCHON_ROLE, admin);
        _grantRole(COMPLIANCE_ROLE, admin);
        // Royalty integration: 5% default to the admin treasury; route via ARC_RoyaltyRouter in deployment.
        _setDefaultRoyalty(admin, 500);
    }

    /// @notice Mint a new soulbound land deed.
    function mintDeed(
        address to,
        string memory parcelId,
        string memory region,
        string memory uri
    ) external onlyRole(MINTER_ROLE) returns (uint256) {
        require(to != address(0), "LandDeed: zero recipient");
        uint256 tokenId = ++_nextTokenId;
        _safeMint(to, tokenId);
        _setTokenURI(tokenId, uri);
        _soulbound[tokenId] = true;
        _deeds[tokenId] = Deed({
            parcelId: parcelId,
            region: region,
            steward: address(0),
            reputation: 100,
            violationCount: 0,
            active: true
        });
        emit DeedMinted(tokenId, to, parcelId, region);
        return tokenId;
    }

    /// @notice Assign a steward to a deed and grant them STEWARD_ROLE.
    function assignSteward(uint256 tokenId, address steward) external onlyOwner {
        _requireOwned(tokenId);
        require(steward != address(0), "LandDeed: zero steward");
        _deeds[tokenId].steward = steward;
        _grantRole(STEWARD_ROLE, steward);
        emit StewardAssigned(tokenId, steward);
    }

    /// @notice Update a deed's reputation. Callable by the deed's steward or the owner.
    function updateReputation(uint256 tokenId, uint256 delta, bool positive) external {
        _requireOwned(tokenId);
        bool isDeedSteward = _deeds[tokenId].steward == msg.sender && hasRole(STEWARD_ROLE, msg.sender);
        require(isDeedSteward || msg.sender == owner(), "LandDeed: not steward or owner");

        Deed storage deed = _deeds[tokenId];
        if (positive) {
            deed.reputation += delta;
        } else {
            deed.reputation = deed.reputation > delta ? deed.reputation - delta : 0;
        }
        emit ReputationUpdated(tokenId, deed.reputation);
    }

    /// @notice Flag a compliance violation. Increments violationCount and applies
    ///         a reputation penalty of 10 per violation.
    function flagViolation(uint256 tokenId, string memory reason) external onlyRole(COMPLIANCE_ROLE) {
        _requireOwned(tokenId);
        Deed storage deed = _deeds[tokenId];
        deed.violationCount += 1;
        deed.reputation = deed.reputation > VIOLATION_REPUTATION_PENALTY
            ? deed.reputation - VIOLATION_REPUTATION_PENALTY
            : 0;
        emit ViolationFlagged(tokenId, reason, deed.violationCount);
    }

    /// @notice Soulbound option: owner may release a deed (e.g. for lawful land transfer).
    function setSoulbound(uint256 tokenId, bool soulbound_) external onlyOwner {
        _requireOwned(tokenId);
        _soulbound[tokenId] = soulbound_;
        emit SoulboundSet(tokenId, soulbound_);
    }

    function isSoulbound(uint256 tokenId) external view returns (bool) {
        _requireOwned(tokenId);
        return _soulbound[tokenId];
    }

    /// @notice Assign a digital asset to a deed — everything must have its own land.
    function assignDigitalAsset(uint256 tokenId, string calldata assetRef) external onlyRole(ARCHON_ROLE) {
        _requireOwned(tokenId);
        _digitalAssets[tokenId] = assetRef;
        emit DigitalAssetAssigned(tokenId, assetRef);
    }

    function digitalAssetOf(uint256 tokenId) external view returns (string memory) {
        _requireOwned(tokenId);
        return _digitalAssets[tokenId];
    }

    function getDeed(uint256 tokenId) external view returns (Deed memory) {
        _requireOwned(tokenId);
        return _deeds[tokenId];
    }

    // ---- Soulbound enforcement ----

    /// @dev Allow minting (from == address(0)) and burning (to == address(0));
    ///      block every other transfer while the deed is soulbound.
    function _update(address to, uint256 tokenId, address auth) internal override returns (address) {
        address from = _ownerOf(tokenId);
        if (from != address(0) && to != address(0) && _soulbound[tokenId]) {
            revert("LandDeed: soulbound, transfers disabled");
        }
        return super._update(to, tokenId, auth);
    }

    /// @dev Approvals are meaningless for soulbound tokens; block them outright.
    function approve(address, uint256) public pure override(ERC721, IERC721) {
        revert("LandDeed: soulbound, approvals disabled");
    }

    function setApprovalForAll(address, bool) public pure override(ERC721, IERC721) {
        revert("LandDeed: soulbound, approvals disabled");
    }

    // ---- Required overrides ----

    function tokenURI(uint256 tokenId) public view override(ERC721, ERC721URIStorage) returns (string memory) {
        return super.tokenURI(tokenId);
    }

    function supportsInterface(bytes4 interfaceId)
        public
        view
        override(ERC721, ERC721URIStorage, AccessControl, ERC2981)
        returns (bool)
    {
        return super.supportsInterface(interfaceId);
    }
}
