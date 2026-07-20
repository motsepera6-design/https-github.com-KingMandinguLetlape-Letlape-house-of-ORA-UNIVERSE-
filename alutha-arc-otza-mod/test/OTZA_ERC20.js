const { expect } = require("chai");
const { ethers } = require("hardhat");

describe("OTZA_ERC20", function () {
  let admin, minter, pauser, alice, bob, otza;

  const MINTER_ROLE = ethers.keccak256(ethers.toUtf8Bytes("MINTER_ROLE"));
  const PAUSER_ROLE = ethers.keccak256(ethers.toUtf8Bytes("PAUSER_ROLE"));
  const DEFAULT_ADMIN_ROLE = ethers.ZeroHash;
  const MAX_SUPPLY = 1_000_000_000n * 10n ** 18n;

  beforeEach(async function () {
    [admin, minter, pauser, alice, bob] = await ethers.getSigners();
    otza = await (await ethers.getContractFactory("OTZA_ERC20")).deploy(admin.address);
    await otza.connect(admin).grantRole(MINTER_ROLE, minter.address);
    await otza.connect(admin).grantRole(PAUSER_ROLE, pauser.address);
  });

  it("has correct name, symbol, decimals and MAX_SUPPLY", async function () {
    expect(await otza.name()).to.equal("OTZA");
    expect(await otza.symbol()).to.equal("OTZA");
    expect(await otza.decimals()).to.equal(18);
    expect(await otza.MAX_SUPPLY()).to.equal(MAX_SUPPLY);
  });

  it("grants admin all roles at deployment", async function () {
    expect(await otza.hasRole(DEFAULT_ADMIN_ROLE, admin.address)).to.be.true;
    expect(await otza.hasRole(MINTER_ROLE, admin.address)).to.be.true;
    expect(await otza.hasRole(PAUSER_ROLE, admin.address)).to.be.true;
  });

  it("MINTER_ROLE can mint within the cap", async function () {
    const amount = ethers.parseEther("1000");
    await expect(otza.connect(minter).mint(alice.address, amount))
      .to.emit(otza, "Transfer")
      .withArgs(ethers.ZeroAddress, alice.address, amount);
    expect(await otza.balanceOf(alice.address)).to.equal(amount);
    expect(await otza.totalSupply()).to.equal(amount);
  });

  it("enforces the 1B max-supply cap", async function () {
    await expect(otza.connect(minter).mint(alice.address, MAX_SUPPLY + 1n)).to.be.revertedWith(
      "OTZA: max supply exceeded"
    );

    await otza.connect(minter).mint(alice.address, MAX_SUPPLY);
    expect(await otza.totalSupply()).to.equal(MAX_SUPPLY);
    await expect(otza.connect(minter).mint(alice.address, 1n)).to.be.revertedWith(
      "OTZA: max supply exceeded"
    );
  });

  it("reverts when a non-minter mints", async function () {
    await expect(otza.connect(alice).mint(alice.address, 1n))
      .to.be.revertedWithCustomError(otza, "AccessControlUnauthorizedAccount")
      .withArgs(alice.address, MINTER_ROLE);
  });

  it("stakes tokens: contract holds them, stakedBalance and votingPower track", async function () {
    const amount = ethers.parseEther("500");
    await otza.connect(minter).mint(alice.address, amount);

    const stakeAmt = ethers.parseEther("200");
    await expect(otza.connect(alice).stake(stakeAmt))
      .to.emit(otza, "Staked")
      .withArgs(alice.address, stakeAmt);

    expect(await otza.balanceOf(alice.address)).to.equal(amount - stakeAmt);
    expect(await otza.balanceOf(await otza.getAddress())).to.equal(stakeAmt);
    expect(await otza.stakedBalance(alice.address)).to.equal(stakeAmt);
    expect(await otza.votingPower(alice.address)).to.equal(stakeAmt);
  });

  it("unstakes tokens back to the holder", async function () {
    const amount = ethers.parseEther("500");
    await otza.connect(minter).mint(alice.address, amount);
    await otza.connect(alice).stake(amount);

    const unstakeAmt = ethers.parseEther("150");
    await expect(otza.connect(alice).unstake(unstakeAmt))
      .to.emit(otza, "Unstaked")
      .withArgs(alice.address, unstakeAmt);

    expect(await otza.balanceOf(alice.address)).to.equal(unstakeAmt);
    expect(await otza.stakedBalance(alice.address)).to.equal(amount - unstakeAmt);
    expect(await otza.votingPower(alice.address)).to.equal(amount - unstakeAmt);
  });

  it("reverts when unstaking more than staked", async function () {
    await otza.connect(minter).mint(alice.address, ethers.parseEther("10"));
    await otza.connect(alice).stake(ethers.parseEther("10"));
    await expect(otza.connect(alice).unstake(ethers.parseEther("11"))).to.be.revertedWith(
      "OTZA: insufficient staked balance"
    );
  });

  it("pause blocks transfers and unpause restores them", async function () {
    const amount = ethers.parseEther("100");
    await otza.connect(minter).mint(alice.address, amount);

    await otza.connect(pauser).pause();
    expect(await otza.paused()).to.be.true;
    await expect(otza.connect(alice).transfer(bob.address, 1n)).to.be.revertedWithCustomError(
      otza,
      "EnforcedPause"
    );

    await otza.connect(pauser).unpause();
    expect(await otza.paused()).to.be.false;
    await expect(otza.connect(alice).transfer(bob.address, amount))
      .to.emit(otza, "Transfer")
      .withArgs(alice.address, bob.address, amount);
  });

  it("reverts when a non-pauser pauses", async function () {
    await expect(otza.connect(alice).pause())
      .to.be.revertedWithCustomError(otza, "AccessControlUnauthorizedAccount")
      .withArgs(alice.address, PAUSER_ROLE);
  });
});
