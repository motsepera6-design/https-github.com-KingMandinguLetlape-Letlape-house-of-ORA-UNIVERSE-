import { BaseAgent } from "./BaseAgent";

/**
 * Neo Sentinel — Eyes of the Rhino.
 * Threat detection + ARC/OTZA monitoring. Nothing crosses the land unseen.
 */
export class NeoSentinel extends BaseAgent {
  private anomaliesSmelled = 0;

  constructor(bus: ConstructorParameters<typeof BaseAgent>[2]) {
    super("Neo Sentinel", "Eyes of the Rhino — ARC/OTZA Watch", bus);
  }

  protected sense(): void {
    this.anomaliesSmelled += 1;
    if (this.anomaliesSmelled % 3 === 0) {
      this.raiseThreat({
        target: "ARC Sovereign Land perimeter",
        description: `Anomaly cluster #${this.anomaliesSmelled} — unauthorized movement near the deeds`,
        level: "ALERT",
      });
    }
  }

  scan(target: string): void {
    console.log(`  [EYES] Neo Sentinel scans ${target}... the Rhino misses nothing.`);
  }
}
