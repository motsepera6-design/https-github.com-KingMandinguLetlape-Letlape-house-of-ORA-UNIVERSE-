const { ethers } = require("hardhat");

async function main() {
  const [deployer, treasury, creator, landSteward, communityVault, liquidityReserve] =
    await ethers.getSigners();

  console.log("Deploying Alutha Alpha ARC + OTZA module v2 with deployer:", deployer.address);

  // 1. ARC_RoyaltyRouter — constitutional split: treasury 30%, rest allocated, sum 100%.
  const Router = await ethers.getContractFactory("ARC_RoyaltyRouter");
  const router = await Router.deploy(
    treasury.address,
    creator.address,
    landSteward.address,
    communityVault.address,
    liquidityReserve.address,
    3000, // treasury 30% (constitutional floor)
    2500, // creator 25%
    2000, // land steward 20%
    1500, // community vault 15%
    1000 // liquidity reserve 10%
  );
  await router.waitForDeployment();
  console.log("ARC_RoyaltyRouter deployed to:", await router.getAddress());

  // 2. OTZA_ERC20 — 1B max supply governance/utility token.
  const OTZA = await ethers.getContractFactory("OTZA_ERC20");
  const otza = await OTZA.deploy(deployer.address);
  await otza.waitForDeployment();
  console.log("OTZA_ERC20 deployed to:", await otza.getAddress());

  // 3. LandDeed721 — soulbound land deeds with ERC-2981 royalties.
  const LandDeed = await ethers.getContractFactory("LandDeed721");
  const deed = await LandDeed.deploy(deployer.address);
  await deed.waitForDeployment();
  console.log("LandDeed721 deployed to:", await deed.getAddress());

  // 4. MineralShare1155 — pool-based mineral rights with royalty integration.
  const MineralShare = await ethers.getContractFactory("MineralShare1155");
  const shares = await MineralShare.deploy(
    deployer.address,
    "https://api.alutha.network/minerals/{id}.json"
  );
  await shares.waitForDeployment();
  console.log("MineralShare1155 deployed to:", await shares.getAddress());

  // Smoke check: route 1 ETH through the royalty router.
  const tx = await deployer.sendTransaction({
    to: await router.getAddress(),
    value: ethers.parseEther("1"),
  });
  await tx.wait();
  console.log("Smoke distribution of 1 ETH through ARC_RoyaltyRouter complete");
  console.log("  treasury balance:", ethers.formatEther(await ethers.provider.getBalance(treasury.address)), "ETH");
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
