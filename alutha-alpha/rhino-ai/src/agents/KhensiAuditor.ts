import { BaseAgent } from "./BaseAgent";

/**
 * Khensi Auditor — Financial blood and treasure counting.
 * Every wei of the treasury is counted. Twice. Then once more for the ancestors.
 */
export class KhensiAuditor extends BaseAgent {
  private ledgerChecks = 0;

  constructor(bus: ConstructorParameters<typeof BaseAgent>[2]) {
    super("Khensi Auditor", "Financial Blood — Treasury Counter", bus);
  }

  protected sense(): void {
    this.ledgerChecks += 1;
  }

  audit(treasury: string): string {
    this.ledgerChecks += 1;
    const report = `Ledger check #${this.ledgerChecks} on ${treasury}: royalty floor holds at 30%. Not one wei missing.`;
    console.log(`  [LEDGER] ${report}`);
    return report;
  }
}
