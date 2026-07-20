const { expect } = require("chai");
const { ethers } = require("hardhat");

describe("ARC_RoyaltyRouter", function () {
  let owner, treasury, creator, steward, community, liquidity, outsider;
  let router;

  const SPLIT = [3000n, 2500n, 2000n, 1500n, 1000n];

  function deployRouter(shares) {
    return ethers
      .getContractFactory("ARC_RoyaltyRouter")
      .then((f) =>
        f.deploy(
          treasury.address,
          creator.address,
          steward.address,
          community.address,
          liquidity.address,
          shares[0],
          shares[1],
          shares[2],
          shares[3],
          shares[4]
        )
      );
  }

  beforeEach(async function () {
    [owner, treasury, creator, steward, community, liquidity, outsider] = await ethers.getSigners();
    router = await deployRouter(SPLIT);
  });

  it("stores recipients and the initial split", async function () {
    expect(await router.treasury()).to.equal(treasury.address);
    expect(await router.creator()).to.equal(creator.address);
    expect(await router.landSteward()).to.equal(steward.address);
    expect(await router.communityVault()).to.equal(community.address);
    expect(await router.liquidityReserve()).to.equal(liquidity.address);
    expect(await router.treasuryBps()).to.equal(3000n);
    expect(await router.creatorBps()).to.equal(2500n);
    expect(await router.landStewardBps()).to.equal(2000n);
    expect(await router.communityVaultBps()).to.equal(1500n);
    expect(await router.liquidityReserveBps()).to.equal(1000n);
  });

  it("reverts in constructor when treasury share < 30%", async function () {
    await expect(deployRouter([2999n, 2501n, 2000n, 1500n, 1000n])).to.be.revertedWith(
      "ARC: treasury share below 30%"
    );
  });

  it("reverts in constructor when shares do not sum to 10000", async function () {
    await expect(deployRouter([3000n, 2500n, 2000n, 1500n, 999n])).to.be.revertedWith(
      "ARC: shares must sum to 10000"
    );
  });

  it("splits an incoming payment 5 ways with exact math and moves balances", async function () {
    const amount = ethers.parseEther("1");
    const expected = [
      (amount * SPLIT[0]) / 10000n,
      (amount * SPLIT[1]) / 10000n,
      (amount * SPLIT[2]) / 10000n,
      (amount * SPLIT[3]) / 10000n,
      (amount * SPLIT[4]) / 10000n,
    ];
    await expect(
      owner.sendTransaction({ to: await router.getAddress(), value: amount })
    ).to.changeEtherBalances([treasury, creator, steward, community, liquidity], expected);
  });

  it("emits RoyaltiesDistributed and ModuleEvent per distribution", async function () {
    const amount = ethers.parseEther("2.5");
    const expected = SPLIT.map((s) => (amount * s) / 10000n);
    await expect(owner.sendTransaction({ to: await router.getAddress(), value: amount }))
      .to.emit(router, "RoyaltiesDistributed")
      .withArgs(amount, expected[0], expected[1], expected[2], expected[3], expected[4])
      .and.to.emit(router, "ModuleEvent")
      .withArgs("ARC_RoyaltyRouter", "distribute", amount);
  });

  it("leaves no dust in the router (remainder goes to liquidity reserve)", async function () {
    const oddAmount = 123_456_789n; // wei, does not divide evenly
    const routerAddr = await router.getAddress();
    const liquidityBefore = await ethers.provider.getBalance(liquidity.address);
    await owner.sendTransaction({ to: routerAddr, value: oddAmount });
    expect(await ethers.provider.getBalance(routerAddr)).to.equal(0n);
    const floor = SPLIT.map((s) => (oddAmount * s) / 10000n);
    const expectedLiquidity = oddAmount - floor[0] - floor[1] - floor[2] - floor[3];
    const liquidityAfter = await ethers.provider.getBalance(liquidity.address);
    expect(liquidityAfter - liquidityBefore).to.equal(expectedLiquidity);
  });

  it("updateSplit lets the owner set a new valid split", async function () {
    await expect(router.connect(owner).updateSplit(4000, 1500, 1500, 1500, 1500))
      .to.emit(router, "SplitUpdated")
      .withArgs(4000, 1500, 1500, 1500, 1500);
    expect(await router.treasuryBps()).to.equal(4000n);

    const amount = ethers.parseEther("1");
    await expect(
      owner.sendTransaction({ to: await router.getAddress(), value: amount })
    ).to.changeEtherBalances(
      [treasury, creator, steward, community, liquidity],
      [
        ethers.parseEther("0.4"),
        ethers.parseEther("0.15"),
        ethers.parseEther("0.15"),
        ethers.parseEther("0.15"),
        ethers.parseEther("0.15"),
      ]
    );
  });

  it("updateSplit reverts when treasury share < 30%", async function () {
    await expect(
      router.connect(owner).updateSplit(2500, 2500, 2000, 1500, 1500)
    ).to.be.revertedWith("ARC: treasury share below 30%");
  });

  it("updateSplit reverts when shares do not sum to 10000", async function () {
    await expect(
      router.connect(owner).updateSplit(3000, 2500, 2000, 1500, 1001)
    ).to.be.revertedWith("ARC: shares must sum to 10000");
  });

  it("updateSplit reverts for non-owner", async function () {
    await expect(router.connect(outsider).updateSplit(3000, 2500, 2000, 1500, 1000))
      .to.be.revertedWithCustomError(router, "OwnableUnauthorizedAccount")
      .withArgs(outsider.address);
  });

  it("reverts when a recipient rejects the payment", async function () {
    // Deploy a second router whose treasury is the first router? Simpler:
    // use a contract with no receive/fallback as treasury via a fresh router.
    const Rejecter = await ethers.getContractFactory("MineralShare1155");
    const rejecter = await Rejecter.deploy(owner.address, "ipfs://x/{id}.json");
    const f = await ethers.getContractFactory("ARC_RoyaltyRouter");
    const r2 = await f.deploy(
      await rejecter.getAddress(), // ERC1155 has no payable receive -> call fails? (call with empty data hits no receive/fallback)
      creator.address,
      steward.address,
      community.address,
      liquidity.address,
      3000,
      2500,
      2000,
      1500,
      1000
    );
    await expect(
      owner.sendTransaction({ to: await r2.getAddress(), value: ethers.parseEther("1") })
    ).to.be.revertedWith("ARC: forward failed");
  });
});
