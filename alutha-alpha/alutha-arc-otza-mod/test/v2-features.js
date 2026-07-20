const { expect } = require("chai");
const { ethers } = require("hardhat");

describe("Alutha Alpha v2 — Rhino-grade features", function () {
  let admin, hellwatch, alice, bob, outsider;

  const HELLWATCH_ROLE = ethers.keccak256(ethers.toUtf8Bytes("HELLWATCH_ROLE"));
  const ARCHON_ROLE = ethers.keccak256(ethers.toUtf8Bytes("ARCHON_ROLE"));

  let router, otza, deed, shares;

  beforeEach(async function () {
    [admin, hellwatch, alice, bob, outsider] = await ethers.getSigners();

    router = await (await ethers.getContractFactory("ARC_RoyaltyRouter")).deploy(
      admin.address, alice.address, bob.address, admin.address, admin.address,
      3000, 2500, 2000, 1500, 1000
    );
    await router.connect(admin).grantRole(HELLWATCH_ROLE, hellwatch.address);

    otza = await (await ethers.getContractFactory("OTZA_ERC20")).deploy(admin.address);
    await otza.connect(admin).grantRole(HELLWATCH_ROLE, hellwatch.address);
    await otza.connect(admin).mint(alice.address, ethers.parseEther("500000"));

    deed = await (await ethers.getContractFactory("LandDeed721")).deploy(admin.address);
    await deed.connect(admin).mintDeed(alice.address, "P-1", "Kivu", "ipfs://1");

    shares = await (await ethers.getContractFactory("MineralShare1155")).deploy(admin.address, "ipfs://m/{id}.json");
    await shares.connect(admin).createPool(1, "Gold Reef", 100);
  });

  it("OTZA: hellwatchPause is Horn-gated and pauses the token", async function () {
    await expect(otza.connect(hellwatch).hellwatchPause("suspicious outflow"))
      .to.emit(otza, "HellwatchPause").withArgs(hellwatch.address, "suspicious outflow");
    expect(await otza.paused()).to.be.true;
    await expect(otza.connect(outsider).hellwatchPause("x"))
      .to.be.revertedWithCustomError(otza, "AccessControlUnauthorizedAccount")
      .withArgs(outsider.address, HELLWATCH_ROLE);
  });

  it("OTZA: large transfers are flagged for Hellwatch", async function () {
    const big = ethers.parseEther("100000");
    await expect(otza.connect(alice).transfer(bob.address, big))
      .to.emit(otza, "LargeTransferFlagged");
    await expect(otza.connect(alice).transfer(bob.address, ethers.parseEther("99999")))
      .to.not.emit(otza, "LargeTransferFlagged");
  });

  it("Router: flagBypassAttempt is Horn-gated and emits evidence", async function () {
    await expect(router.connect(hellwatch).flagBypassAttempt("side-channel split detected"))
      .to.emit(router, "BypassAttemptFlagged");
    await expect(router.connect(outsider).flagBypassAttempt("x"))
      .to.be.revertedWithCustomError(router, "AccessControlUnauthorizedAccount")
      .withArgs(outsider.address, HELLWATCH_ROLE);
  });

  it("Router: sovereign roles exist and admin holds them", async function () {
    const SOVEREIGN = ethers.keccak256(ethers.toUtf8Bytes("SOVEREIGN_ROLE"));
    const GOV = ethers.keccak256(ethers.toUtf8Bytes("GOVERNANCE_ROLE"));
    expect(await router.hasRole(SOVEREIGN, admin.address)).to.be.true;
    expect(await router.hasRole(GOV, admin.address)).to.be.true;
  });

  it("LandDeed: ERC2981 royalty info is live (5% default)", async function () {
    const sale = ethers.parseEther("10");
    const [receiver, amt] = await deed.royaltyInfo(1, sale);
    expect(receiver).to.equal(admin.address);
    expect(amt).to.equal(sale / 20n);
  });

  it("LandDeed: soulbound option — default locked, owner can release", async function () {
    expect(await deed.isSoulbound(1)).to.be.true;
    await expect(deed.connect(alice).transferFrom(alice.address, bob.address, 1))
      .to.be.revertedWith("LandDeed: soulbound, transfers disabled");
    await expect(deed.connect(admin).setSoulbound(1, false))
      .to.emit(deed, "SoulboundSet").withArgs(1, false);
    await deed.connect(alice).transferFrom(alice.address, bob.address, 1);
    expect(await deed.ownerOf(1)).to.equal(bob.address);
  });

  it("LandDeed: Archon assigns digital assets to deeds", async function () {
    await expect(deed.connect(admin).assignDigitalAsset(1, "globalai.co.za"))
      .to.emit(deed, "DigitalAssetAssigned").withArgs(1, "globalai.co.za");
    expect(await deed.digitalAssetOf(1)).to.equal("globalai.co.za");
    await expect(deed.connect(outsider).assignDigitalAsset(1, "x"))
      .to.be.revertedWithCustomError(deed, "AccessControlUnauthorizedAccount")
      .withArgs(outsider.address, ARCHON_ROLE);
  });

  it("MineralShare: ERC2981 royalty integration live and updatable", async function () {
    const sale = ethers.parseEther("4");
    const [, amt] = await shares.royaltyInfo(1, sale);
    expect(amt).to.equal(sale / 20n);
    await shares.connect(admin).setDefaultRoyalty(bob.address, 1000);
    const [receiver2, amt2] = await shares.royaltyInfo(1, sale);
    expect(receiver2).to.equal(bob.address);
    expect(amt2).to.equal(sale / 10n);
  });
});
