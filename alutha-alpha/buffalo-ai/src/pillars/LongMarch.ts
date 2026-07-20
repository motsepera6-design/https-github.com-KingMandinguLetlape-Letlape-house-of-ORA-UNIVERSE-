import { BasePillar } from "./BasePillar";
import { HerdBus } from "../core/HerdBus";
import { HerdMember } from "../types";
import { buffaloConfig } from "../config/buffalo.config";

/**
 * Long March — Endurance Keeper.
 * Sustainability, load balancing, burnout prevention.
 * The empire is not a sprint. It is a migration.
 */
export class LongMarch extends BasePillar {
  constructor(bus: HerdBus) {
    super("LONG_MARCH", "Long March", bus);
  }

  checkEndurance(members: HerdMember[]): string[] {
    const tired = members.filter((m) => m.morale < buffaloConfig.lowMoraleThreshold || m.capacity < buffaloConfig.lowMoraleThreshold);
    if (tired.length === 0) {
      this.log("The herd walks strong. No one is spent.");
      return [];
    }
    tired.forEach((m) => this.log(`${m.name} is fading (capacity ${m.capacity}, morale ${m.morale}) — rotate, rest, redistribute the load.`));
    return tired.map((m) => m.name);
  }

  enduranceMode(): void {
    this.log("ENDURANCE MODE: low drama, high persistence, steady hooves. We march.");
  }
}
