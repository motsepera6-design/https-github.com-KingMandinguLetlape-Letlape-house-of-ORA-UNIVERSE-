import { BaseClaw } from "./BaseClaw";
import { RunBus } from "../core/RunBus";
import { cheetahConfig } from "../config/cheetah.config";

export interface TrailMark {
  at: number;
  kind: string;
  zone: string;
  note: string;
}

/**
 * Dust Trail — Short Memory.
 * A small ring buffer of the run — the Cheetah remembers little,
 * and only what just happened.
 */
export class DustTrail extends BaseClaw {
  private marks: TrailMark[] = [];

  constructor(bus: RunBus) {
    super("DUST_TRAIL", "Dust Trail — Short Memory", bus);
    this.bus.on("sighting:made", (s) => this.drop("SIGHTING", s.zone, `${s.kind} value=${s.value}`));
    this.bus.on("strike:executed", (r) => this.drop("STRIKE", r.zone, r.action));
    this.bus.on("escalate:rhino", (s) => this.drop("ESCALATE", s.zone, "to the horn"));
    this.bus.on("handoff:buffalo", (s) => this.drop("HANDOFF", s.zone, "to the herd"));
    this.bus.on("disengage", (id, reason) => this.drop("DISENGAGE", id, reason));
  }

  drop(kind: string, zone: string, note: string): void {
    this.marks.push({ at: Date.now(), kind, zone, note });
    if (this.marks.length > cheetahConfig.dustTrailSize) this.marks.shift();
  }

  recent(n = 10): TrailMark[] { return this.marks.slice(-n); }
  size(): number { return this.marks.length; }
}
