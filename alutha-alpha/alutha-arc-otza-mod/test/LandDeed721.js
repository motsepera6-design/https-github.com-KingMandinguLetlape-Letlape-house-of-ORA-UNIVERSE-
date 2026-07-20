const { expect } = require("chai");
const { ethers } = require("hardhat");

describe("LandDeed721", function () {
  let owner, minter, compliance, steward, alice, bob, deed;

  const MINTER_ROLE = ethers.keccak256(ethers.toUtf8Bytes("MINTER_ROLE"));
  const STEWARD_ROLE = ethers.keccak256(ethers.toUtf8Bytes("STEWARD_ROLE"));
  const COMPLIANCE_ROLE = ethers.keccak256(ethers.toUtf8Bytes("COMPLIANCE_ROLE"));

  beforeEach(async function () {
    [owner, minter, compliance, steward, alice, bob] = await ethers.getSigners();
    deed = await (await ethers.getContractFactory("LandDeed721")).deploy(owner.address);
    await deed.connect(owner).grantRole(MINTER_ROLE, minter.address);
    await deed.connect(owner).grantRole(COMPLIANCE_ROLE, compliance.address);
  });

  async function mintToAlice() {
    return deed.connect(minter).mintDeed(alice.address, "PARCEL-001", "Kivu North", "ipfs://deed/1");
  }

  it("mints a deed with metadata, ownership and URI", async function () {
    await expect(mintToAlice())
      .to.emit(deed, "DeedMinted")
      .withArgs(1, alice.address, "PARCEL-001", "Kivu North");

    expect(await deed.ownerOf(1)).to.equal(alice.address);
    expect(await deed.tokenURI(1)).to.equal("ipfs://deed/1");

    const d = await deed.getDeed(1);
    expect(d.parcelId).to.equal("PARCEL-001");
    expect(d.region).to.equal("Kivu North");
    expect(d.steward).to.equal(ethers.ZeroAddress);
    expect(d.reputation).to.equal(100n);
    expect(d.violationCount).to.equal(0n);
    expect(d.active).to.be.true;
  });

  it("reverts when a non-minter mints", async function () {
    await expect(deed.connect(alice).mintDeed(alice.address, "P", "R", "ipfs://x"))
      .to.be.revertedWithCustomError(deed, "AccessControlUnauthorizedAccount")
      .withArgs(alice.address, MINTER_ROLE);
  });

  it("is soulbound: transfers revert", async function () {
    await mintToAlice();
    await expect(
      deed.connect(alice).transferFrom(alice.address, bob.address, 1)
    ).to.be.revertedWith("LandDeed: soulbound, transfers disabled");
    await expect(
      deed.connect(alice)["safeTransferFrom(address,address,uint256)"](alice.address, bob.address, 1)
    ).to.be.revertedWith("LandDeed: soulbound, transfers disabled");
  });

  it("is soulbound: approvals revert", async function () {
    await mintToAlice();
    await expect(deed.connect(alice).approve(bob.address, 1)).to.be.revertedWith(
      "LandDeed: soulbound, approvals disabled"
    );
    await expect(deed.connect(alice).setApprovalForAll(bob.address, true)).to.be.revertedWith(
      "LandDeed: soulbound, approvals disabled"
    );
  });

  it("owner can assign a steward, granting STEWARD_ROLE", async function () {
    await mintToAlice();
    await expect(deed.connect(owner).assignSteward(1, steward.address))
      .to.emit(deed, "StewardAssigned")
      .withArgs(1, steward.address);

    expect((await deed.getDeed(1)).steward).to.equal(steward.address);
    expect(await deed.hasRole(STEWARD_ROLE, steward.address)).to.be.true;
  });

  it("reverts when a non-owner assigns a steward", async function () {
    await mintToAlice();
    await expect(deed.connect(alice).assignSteward(1, steward.address))
      .to.be.revertedWithCustomError(deed, "OwnableUnauthorizedAccount")
      .withArgs(alice.address);
  });

  it("steward can update reputation (positive and negative, floored at 0)", async function () {
    await mintToAlice();
    await deed.connect(owner).assignSteward(1, steward.address);

    await expect(deed.connect(steward).updateReputation(1, 25, true))
      .to.emit(deed, "ReputationUpdated")
      .withArgs(1, 125);
    expect((await deed.getDeed(1)).reputation).to.equal(125n);

    await expect(deed.connect(steward).updateReputation(1, 50, false))
      .to.emit(deed, "ReputationUpdated")
      .withArgs(1, 75);
    expect((await deed.getDeed(1)).reputation).to.equal(75n);

    await expect(deed.connect(steward).updateReputation(1, 500, false))
      .to.emit(deed, "ReputationUpdated")
      .withArgs(1, 0);
    expect((await deed.getDeed(1)).reputation).to.equal(0n);
  });

  it("owner can update reputation", async function () {
    await mintToAlice();
    await expect(deed.connect(owner).updateReputation(1, 10, true))
      .to.emit(deed, "ReputationUpdated")
      .withArgs(1, 110);
  });

  it("reverts when an unrelated account updates reputation", async function () {
    await mintToAlice();
    await expect(deed.connect(bob).updateReputation(1, 10, true)).to.be.revertedWith(
      "LandDeed: not steward or owner"
    );
  });

  it("compliance flags a violation: count increments, reputation drops by 10", async function () {
    await mintToAlice();
    await expect(deed.connect(compliance).flagViolation(1, "unlicensed logging"))
      .to.emit(deed, "ViolationFlagged")
      .withArgs(1, "unlicensed logging", 1);

    let d = await deed.getDeed(1);
    expect(d.violationCount).to.equal(1n);
    expect(d.reputation).to.equal(90n);

    await expect(deed.connect(compliance).flagViolation(1, "boundary breach"))
      .to.emit(deed, "ViolationFlagged")
      .withArgs(1, "boundary breach", 2);

    d = await deed.getDeed(1);
    expect(d.violationCount).to.equal(2n);
    expect(d.reputation).to.equal(80n);
  });

  it("reverts when a non-compliance account flags a violation", async function () {
    await mintToAlice();
    await expect(deed.connect(alice).flagViolation(1, "x"))
      .to.be.revertedWithCustomError(deed, "AccessControlUnauthorizedAccount")
      .withArgs(alice.address, COMPLIANCE_ROLE);
  });
});
