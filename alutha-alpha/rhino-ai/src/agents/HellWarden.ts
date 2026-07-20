import { BaseAgent } from "./BaseAgent";

/**
 * Hell Warden — the Jail. The holding ground.
 * What the Charge catches, the Warden keeps.
 */
export class HellWarden extends BaseAgent {
  private cells: string[] = [];

  constructor(bus: ConstructorParameters<typeof BaseAgent>[2]) {
    super("Hell Warden", "The Holding Ground — Hellwatch Jail", bus);
  }

  protected sense(): void {
    // Patrols the cells. Counts the held. Twice.
  }

  detain(entity: string, reason: string): void {
    this.cells.push(entity);
    this.enforce("DETAIN", entity, reason, "Article III - The Constitution is supreme over every agent.");
    console.log(`  [JAIL] ${entity} held. Cell count: ${this.cells.length}. The Warden does not lose keys.`);
  }

  heldCount(): number {
    return this.cells.length;
  }
}
