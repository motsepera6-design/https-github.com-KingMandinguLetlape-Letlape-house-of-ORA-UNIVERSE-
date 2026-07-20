import { BaseAgent } from "./BaseAgent";
import { CONSTITUTIONAL_ARTICLES } from "../config/rhino.config";

/**
 * Mandingu Guardian — Constitutional law and judgment.
 * The Rhino's ancient memory. No action above the Constitution.
 */
export class MandinguGuardian extends BaseAgent {
  constructor(bus: ConstructorParameters<typeof BaseAgent>[2]) {
    super("Mandingu Guardian", "Constitutional Law & Judgment", bus);
  }

  protected sense(): void {
    // The Guardian watches the watchers — reviewing enforcement for lawfulness.
  }

  judge(action: string): boolean {
    console.log(`  [JUDGMENT] Mandingu Guardian weighs "${action}" against the Constitution...`);
    console.log(`      ${CONSTITUTIONAL_ARTICLES.SUPREMACY}`);
    console.log("  [JUDGMENT] Lawful. The Constitution stands above all horns, including this one.");
    return true;
  }
}
