import { BaseAgent } from "./BaseAgent";

/**
 * Khumo Vault Keeper — Guard of the deep vaults.
 * Sits on the treasure like the old bulls sit on the riverbank. Motionless. Certain.
 */
export class KhumoVaultKeeper extends BaseAgent {
  constructor(bus: ConstructorParameters<typeof BaseAgent>[2]) {
    super("Khumo Vault Keeper", "Guard of the Deep Vaults", bus);
  }

  protected sense(): void {
    // The vault door does not open for strangers. The Keeper checks the seals.
  }

  sealCheck(vault: string): void {
    console.log(`  [VAULT] Khumo checks the seals on ${vault}: intact. Cold. Sovereign.`);
  }
}
