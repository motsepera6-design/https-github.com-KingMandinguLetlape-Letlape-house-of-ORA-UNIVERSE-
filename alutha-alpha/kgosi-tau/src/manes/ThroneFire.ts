import { BaseMane } from "./BaseMane";
import { ThroneBus } from "../core/ThroneBus";

/** Mane 1 — Royal Presence: "Throne Fire". Projects sovereign authority. */
export class ThroneFire extends BaseMane {
  private lit = false;

  constructor(bus: ThroneBus) {
    super("THRONE_FIRE", "Royal Presence — Throne Fire", bus);
  }

  ignite(): void {
    this.lit = true;
    this.log("the Throne Fire is lit — the realm knows its king is present");
  }

  isLit(): boolean { return this.lit; }
}
