import { BaseMane } from "./BaseMane";
import { ThroneBus } from "../core/ThroneBus";
import { kgosiConfig } from "../config/kgosi.config";
import { IronHeart } from "./IronHeart";

/** Mane 4 — Realm Protection: "King's Shield". Watches health & dignity of the empire. */
export class KingsShield extends BaseMane {
  constructor(bus: ThroneBus, private heart: IronHeart) {
    super("KINGS_SHIELD", "Realm Protection — King's Shield", bus);
  }

  inspect(): void {
    const h = this.heart.realmHealth();
    if (h.dignity < kgosiConfig.dignityFloor) {
      this.bus.emit("dignity:guarded", `Realm dignity at ${h.dignity} — below floor ${kgosiConfig.dignityFloor}. Restore honour.`);
      this.log(`ALARM: dignity ${h.dignity} below floor`);
    } else {
      this.log(`realm stands with dignity ${h.dignity}, unity ${h.unity}, courage ${h.courage}`);
    }
  }
}
