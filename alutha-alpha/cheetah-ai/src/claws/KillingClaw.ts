import { v4 as uuid } from "uuid";
import { BaseClaw } from "./BaseClaw";
import { RunBus } from "../core/RunBus";
import { Sighting, StrikeRecord } from "../types";

/**
 * Killing Claw — Precision Strike.
 * Fast, light, reversible execution. No collateral.
 */
export class KillingClaw extends BaseClaw {
  private strikes = 0;

  constructor(bus: RunBus) {
    super("KILLING_CLAW", "Killing Claw — Precision Strike", bus);
  }

  strike(s: Sighting, action: string): StrikeRecord {
    this.strikes += 1;
    const rec: StrikeRecord = {
      id: uuid(),
      sightingId: s.id,
      action,
      zone: s.zone,
      startedAt: Date.now(),
      completedAt: Date.now() + s.estimatedCostMs,
      collateral: "NONE",
    };
    this.log(`STRIKE #${this.strikes} on ${s.zone}: ${action} (value ${s.value}, cost ${s.estimatedCostMs}ms, collateral NONE)`);
    this.bus.emit("strike:executed", rec);
    return rec;
  }

  strikeCount(): number { return this.strikes; }
}
