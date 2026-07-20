import { BaseClaw } from "./BaseClaw";
import { RunBus } from "../core/RunBus";
import { Sighting, Decision } from "../types";
import { cheetahConfig } from "../config/cheetah.config";

/**
 * Sprint Core — Acceleration.
 * Extreme reaction speed and rapid decision loops.
 * The five Hard Rules live HERE — enforced on every decision.
 */
export class SprintCore extends BaseClaw {
  private loops = 0;

  constructor(bus: RunBus) {
    super("SPRINT_CORE", "Sprint Core — Acceleration", bus);
  }

  decide(s: Sighting): Decision {
    this.loops += 1;

    if (s.weight === "HEAVY" || !s.reversible || (s.kind === "THREAT" && s.value >= cheetahConfig.heavyValueThreshold)) {
      return this.rule(s, "ESCALATE_RHINO", "Law II");
    }
    if (s.sustained) {
      return this.rule(s, "HANDOFF_BUFFALO", "Law III");
    }
    if (s.estimatedCostMs > cheetahConfig.maxCommitmentMs) {
      return this.rule(s, "DISENGAGE", "Law IV — cost too high, abandoning line");
    }
    if (s.value >= 30) {
      return this.rule(s, "STRIKE", "Law I");
    }
    return this.rule(s, "WATCH", "low value — silent watch");
  }

  private rule(s: Sighting, d: Decision, basis: string): Decision {
    this.log(`Loop #${this.loops}: ${s.zone} → ${d} (${basis})`);
    this.bus.emit("decision:made", s, d);
    return d;
  }

  loopCount(): number { return this.loops; }
}
