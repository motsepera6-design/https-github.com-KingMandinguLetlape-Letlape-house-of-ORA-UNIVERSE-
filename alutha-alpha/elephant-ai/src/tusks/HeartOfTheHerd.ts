import { BaseTusk } from "./BaseTusk";
import { MemoryBus } from "../core/MemoryBus";

export type HerdHealth = "THRIVING" | "WEARY" | "FRACTURING" | "HEALING";

/** Tusk 5 — Emotional Resonance: "Heart of the Herd". Reads The Mark's deeper state. */
export class HeartOfTheHerd extends BaseTusk {
  private state: HerdHealth = "HEALING";

  constructor(bus: MemoryBus) {
    super("HEART_OF_THE_HERD", "Emotional Resonance — Heart of the Herd", bus);
  }

  read(): HerdHealth { return this.state; }

  feel(state: HerdHealth, note: string): void {
    this.state = state;
    this.log(`the herd feels: ${state} — ${note}`);
    if (state === "FRACTURING") {
      this.bus.emit("legacy:guarded", `The herd fractures: ${note}. Guard the bloodline.`);
    }
  }
}
