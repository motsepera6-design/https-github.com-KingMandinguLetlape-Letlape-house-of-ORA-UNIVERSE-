import { BasePillar } from "./BasePillar";
import { HerdBus } from "../core/HerdBus";
import { BUFFALO_LAW } from "../config/buffalo.config";

/**
 * Herd Wall — Collective Shield.
 * Organizes the herd's weight BEHIND the Rhino's horn when the whole
 * territory is threatened. The wall never replaces the horn — it backs it.
 */
export class HerdWall extends BasePillar {
  constructor(bus: HerdBus) {
    super("HERD_WALL", "Herd Wall", bus);
  }

  formWall(reason: string): void {
    this.log(`HERD WALL FORMING — ${reason}. A thousand shoulders, one direction.`);
    this.log(BUFFALO_LAW.BOUNDARY);
  }

  supportCharge(target: string): void {
    this.log(`Unified Charge Support: the herd's weight moves behind the Rhino toward ${target}.`);
    this.bus.emit("charge:support", target);
  }
}
