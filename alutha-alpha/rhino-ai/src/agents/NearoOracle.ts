import { BaseAgent } from "./BaseAgent";

/**
 * Nearo Oracle — Foresight of the Rhino.
 * Smells tomorrow's storm on today's wind.
 */
export class NearoOracle extends BaseAgent {
  constructor(bus: ConstructorParameters<typeof BaseAgent>[2]) {
    super("Nearo Oracle", "Foresight — the Wind Reader", bus);
  }

  protected sense(): void {
    // Foresight patrol: pattern-watching, no noise unless the wind shifts.
  }

  foresee(hoursAhead: number): string {
    const reading = `Wind reading ${hoursAhead}h out: treasury flows steady, land quiet, one cloud on the horizon.`;
    console.log(`  [FORESIGHT] ${reading}`);
    return reading;
  }
}
