import { v4 as uuid } from "uuid";
import { BasePillar } from "./BasePillar";
import { HerdBus } from "../core/HerdBus";
import { MarchEntry } from "../types";

/**
 * Trail Blazer — Path Maker.
 * Turns high-level sovereign decisions into concrete trails:
 * execution plans, task flows, and the Memory of the March.
 */
export class TrailBlazer extends BasePillar {
  private march: MarchEntry[] = [];

  constructor(bus: HerdBus) {
    super("TRAIL_BLAZER", "Trail Blazer", bus);
  }

  makeTrail(decision: string, steps: string[]): MarchEntry {
    const entry: MarchEntry = {
      id: uuid(),
      campaign: decision,
      state: "STARTED",
      note: `Trail cut with ${steps.length} steps: ${steps.join(" → ")}`,
      at: Date.now(),
    };
    this.march.push(entry);
    this.log(`Trail cut for "${decision}": ${steps.length} steps. The herd knows where to walk.`);
    this.bus.emit("march:entry", entry);
    return entry;
  }

  complete(campaign: string): void {
    const e = this.march.find((m) => m.campaign === campaign);
    if (e) { e.state = "COMPLETED"; this.log(`"${campaign}" — ground covered. Memory of the March updated.`); }
  }

  memoryOfTheMarch(): MarchEntry[] { return [...this.march]; }
}
