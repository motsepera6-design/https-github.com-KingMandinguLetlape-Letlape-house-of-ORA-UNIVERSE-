import { BaseMane } from "./BaseMane";
import { ThroneBus } from "../core/ThroneBus";
import { RealmHealth } from "../types";

/** Mane 2 — Courage & Will: "Iron Heart". Holds courage for hard, final decisions. */
export class IronHeart extends BaseMane {
  private health: RealmHealth = { dignity: 85, unity: 80, courage: 90 };

  constructor(bus: ThroneBus) {
    super("IRON_HEART", "Courage & Will — Iron Heart", bus);
  }

  /** Courage Lock — enables the decision others hesitate to make. */
  lock(difficulty: string): boolean {
    const can = this.health.courage >= 30;
    this.log(`courage lock on "${difficulty}": ${can ? "HELD" : "FALTERING"} (courage ${this.health.courage})`);
    if (can) this.health.courage -= 10; // hard decisions cost will
    return can;
  }

  restore(amount = 20): void {
    this.health.courage = Math.min(100, this.health.courage + amount);
  }

  realmHealth(): RealmHealth { return { ...this.health }; }
}
