import { BaseTusk } from "./BaseTusk";
import { MemoryBus } from "../core/MemoryBus";
import { GenerationalImpact } from "../types";
import { elephantConfig } from "../config/elephant.config";

/** Tusk 2 — Generational Sight: "Future Herd". Scores actions across 3-7 generations. */
export class FutureHerd extends BaseTusk {
  constructor(bus: MemoryBus) {
    super("FUTURE_HERD", "Generational Sight — Future Herd", bus);
  }

  /** Weight an action: 100 = blesses seven generations, 0 = mortgages them all. */
  weigh(action: string, impact: GenerationalImpact, irreversible: boolean): number {
    let score = 50;
    if (impact === "BLESSES") score = 85;
    if (impact === "MORTGAGES") score = 15;
    if (irreversible) score = impact === "BLESSES" ? score + 5 : score - 15;
    score = Math.max(0, Math.min(100, score));
    this.log(`weighed "${action}" across ${elephantConfig.minGenerationsWeighed}-${elephantConfig.generationsWeighed} generations: ${score}/100`);
    return score;
  }

  counsel(action: string, score: number): string {
    if (score >= 70) return `The children will drink from this well. Proceed with pride.`;
    if (score >= 40) return `The dust is undecided. Walk slowly, leave markers.`;
    return `This path is paved with the children's inheritance. The children will inherit this debt.`;
  }
}
