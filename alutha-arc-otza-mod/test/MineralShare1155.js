const { expect } = require("chai");
const { ethers } = require("hardhat");

describe("MineralShare1155", function () {
  let admin, minter, burner, oracle, alice, bob, shares;

  const MINTER_ROLE = ethers.keccak256(ethers.toUtf8Bytes("MINTER_ROLE"));
  const BURNER_ROLE = ethers.keccak256(ethers.toUtf8Bytes("BURNER_ROLE"));
  const ORACLE_ROLE = ethers.keccak256(ethers.toUtf8Bytes("ORACLE_ROLE"));
  const DEFAULT_ADMIN_ROLE = ethers.ZeroHash;

  beforeEach(async function () {
    [admin, minter, burner, oracle, alice, bob] = await ethers.getSigners();
    shares = await (await ethers.getContractFactory("MineralShare1155")).deploy(
      admin.address,
      "https://api.alutha.network/minerals/{id}.json"
    );
    await shares.connect(admin).grantRole(MINTER_ROLE, minter.address);
    await shares.connect(admin).grantRole(BURNER_ROLE, burner.address);
    await shares.connect(admin).grantRole(ORACLE_ROLE, oracle.address);
    await shares.connect(admin).createPool(1, "Kivu Gold Reef", 1000);
  });

  it("creates a pool with event and correct getPool view", async function () {
    await expect(shares.connect(admin).createPool(2, "Ituri Coltan", 500))
      .to.emit(shares, "PoolCreated")
      .withArgs(2, "Ituri Coltan", 500);

    const pool = await shares.getPool(2);
    expect(pool.name).to.equal("Ituri Coltan");
    expect(pool.maxSupply).to.equal(500n);
    expect(pool.mintedSupply).to.equal(0n);
    expect(pool.priceUsd).to.equal(0n);
    expect(pool.active).to.be.true;
  });

  it("reverts creating a duplicate pool", async function () {
    await expect(shares.connect(admin).createPool(1, "Dup", 10)).to.be.revertedWith(
      "MineralShare: pool already exists"
    );
  });

  it("reverts when a non-admin creates a pool", async function () {
    await expect(shares.connect(alice).createPool(9, "Nope", 10))
      .to.be.revertedWithCustomError(shares, "AccessControlUnauthorizedAccount")
      .withArgs(alice.address, DEFAULT_ADMIN_ROLE);
  });

  it("mints shares within the pool cap", async function () {
    await shares.connect(minter).mintShare(alice.address, 1, 400);
    expect(await shares.balanceOf(alice.address, 1)).to.equal(400n);
    expect((await shares.getPool(1)).mintedSupply).to.equal(400n);
  });

  it("reverts when minting over the pool cap", async function () {
    await expect(shares.connect(minter).mintShare(alice.address, 1, 1001)).to.be.revertedWith(
      "MineralShare: exceeds pool max supply"
    );
    await shares.connect(minter).mintShare(alice.address, 1, 1000);
    await expect(shares.connect(minter).mintShare(alice.address, 1, 1)).to.be.revertedWith(
      "MineralShare: exceeds pool max supply"
    );
  });

  it("reverts when a non-minter mints", async function () {
    await expect(shares.connect(alice).mintShare(alice.address, 1, 1))
      .to.be.revertedWithCustomError(shares, "AccessControlUnauthorizedAccount")
      .withArgs(alice.address, MINTER_ROLE);
  });

  it("burns shares, reducing balance and mintedSupply", async function () {
    await shares.connect(minter).mintShare(alice.address, 1, 500);
    await shares.connect(burner).burnShare(alice.address, 1, 200);
    expect(await shares.balanceOf(alice.address, 1)).to.equal(300n);
    expect((await shares.getPool(1)).mintedSupply).to.equal(300n);
  });

  it("reverts when a non-burner burns", async function () {
    await shares.connect(minter).mintShare(alice.address, 1, 10);
    await expect(shares.connect(bob).burnShare(alice.address, 1, 1))
      .to.be.revertedWithCustomError(shares, "AccessControlUnauthorizedAccount")
      .withArgs(bob.address, BURNER_ROLE);
  });

  it("reverts when burning more than minted supply", async function () {
    await shares.connect(minter).mintShare(alice.address, 1, 10);
    await expect(shares.connect(burner).burnShare(alice.address, 1, 11)).to.be.revertedWith(
      "MineralShare: burn exceeds minted supply"
    );
  });

  it("oracle updates the pool price with a PriceUpdated event", async function () {
    const tx = await shares.connect(oracle).updatePrice(1, 1_850_000);
    const receipt = await tx.wait();
    const block = await ethers.provider.getBlock(receipt.blockNumber);

    await expect(tx).to.emit(shares, "PriceUpdated").withArgs(1, 1_850_000, block.timestamp);
    expect((await shares.getPool(1)).priceUsd).to.equal(1_850_000n);
  });

  it("reverts when a non-oracle updates the price", async function () {
    await expect(shares.connect(alice).updatePrice(1, 1))
      .to.be.revertedWithCustomError(shares, "AccessControlUnauthorizedAccount")
      .withArgs(alice.address, ORACLE_ROLE);
  });

  it("reverts on actions against a non-existent pool", async function () {
    await expect(shares.getPool(99)).to.be.revertedWith("MineralShare: pool does not exist");
    await expect(shares.connect(minter).mintShare(alice.address, 99, 1)).to.be.revertedWith(
      "MineralShare: pool does not exist"
    );
    await expect(shares.connect(oracle).updatePrice(99, 1)).to.be.revertedWith(
      "MineralShare: pool does not exist"
    );
  });
});
