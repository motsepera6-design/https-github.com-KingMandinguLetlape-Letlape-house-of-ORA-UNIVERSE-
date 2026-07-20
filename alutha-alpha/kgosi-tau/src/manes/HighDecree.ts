import { v4 as uuid } from "uuid";
import { BaseMane } from "./BaseMane";
import { ThroneBus } from "../core/ThroneBus";
import { RoyalDecree, DecreeDomain } from "../types";
import { ROYAL_SPEECH } from "../config/kgosi.config";

/** Mane 3 — Strategic Command: "High Decree". Issues binding high-level direction. */
export class HighDecree extends BaseMane {
  private decrees: RoyalDecree[] = [];

  constructor(bus: ThroneBus) {
    super("HIGH_DECREE", "Strategic Command — High Decree", bus);
  }

  draft(domain: DecreeDomain, command: string, irreversible: boolean): RoyalDecree {
    const d: RoyalDecree = {
      id: uuid(), domain, command, irreversible, issuedAt: Date.now(),
      status: "ISSUED", elephantConsulted: false, sovereignRatified: false,
    };
    this.decrees.push(d);
    console.log(`  [KGOSI_TAU] ${ROYAL_SPEECH.DECREE} ${command}`);
    this.bus.emit("decree:issued", d);
    return d;
  }

  seal(d: RoyalDecree): void {
    d.status = "ALIGNED";
    this.bus.emit("decree:aligned", d);
    this.log(`decree sealed: "${d.command}" — ${ROYAL_SPEECH.SET}`);
  }

  block(d: RoyalDecree, reason: string): void {
    d.status = reason.includes("Elephant") || reason.includes("veto") ? "BLOCKED_BY_VETO" : "BLOCKED_BY_LAW";
    this.bus.emit("decree:blocked", d, reason);
    this.log(`decree BLOCKED: "${d.command}" — ${reason}`);
  }

  all(): RoyalDecree[] { return [...this.decrees]; }
}
