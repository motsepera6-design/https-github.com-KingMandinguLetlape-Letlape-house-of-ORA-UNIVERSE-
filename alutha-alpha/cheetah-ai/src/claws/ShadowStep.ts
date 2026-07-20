import { BaseClaw } from "./BaseClaw";
import { RunBus } from "../core/RunBus";

/**
 * Shadow Step — Silent Approach.
 * Moves between watched zones without alerting the field.
 */
export class ShadowStep extends BaseClaw {
  private currentZone: string | null = null;

  constructor(bus: RunBus) {
    super("SHADOW_STEP", "Shadow Step — Silent Approach", bus);
  }

  moveTo(zone: string): void {
    const from = this.currentZone ?? "nowhere";
    this.currentZone = zone;
    this.log(`shadow step: ${from} → ${zone}`);
  }

  where(): string | null { return this.currentZone; }
}
