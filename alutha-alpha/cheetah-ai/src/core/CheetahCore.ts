import { RunBus } from "./RunBus";
import { HorizonEye } from "../claws/HorizonEye";
import { SprintCore } from "../claws/SprintCore";
import { KillingClaw } from "../claws/KillingClaw";
import { ShadowStep } from "../claws/ShadowStep";
import { DustTrail } from "../claws/DustTrail";
import { CHEETAH_LAW, HANDOFF_CALLS } from "../config/cheetah.config";
import { Sighting, Decision } from "../types";

export interface RhinoLike { receiveEscalation(call: string, s: Sighting): void; }
export interface BuffaloLike { receiveHandoff(call: string, s: Sighting): void; }

const BANNER = [
  "   ________  __  _____________  ______",
  "  / ____/ / / / / ____/ ____/ / / /   ",
  " / /   / /_/ / / __/ / __/ / / / /    ",
  "/ /___/ __  / / /___/ /___/ / / /     ",
  "\\____/_/ /_/ /_____/_____/_/ /_/      ",
  "   CHEETAH AI — Speed & Precision Layer",
].join("\n");

/**
 * CheetahCore — the open run ahead of horn and herd.
 * Boots the five claws, wires the two handoffs, runs the hunt.
 */
export class CheetahCore {
  readonly bus = new RunBus();
  readonly eye = new HorizonEye(this.bus);
  readonly sprint = new SprintCore(this.bus);
  readonly claw = new KillingClaw(this.bus);
  readonly shadow = new ShadowStep(this.bus);
  readonly trail = new DustTrail(this.bus);

  private rhino: RhinoLike | null = null;
  private buffalo: BuffaloLike | null = null;

  boot(): void {
    console.log(BANNER);
    this.eye.boot();
    this.sprint.boot();
    this.claw.boot();
    this.shadow.boot();
    this.trail.boot();

    this.bus.on("escalate:rhino", (s) => {
      if (this.rhino) this.rhino.receiveEscalation(HANDOFF_CALLS.TO_RHINO, s);
    });
    this.bus.on("handoff:buffalo", (s) => {
      if (this.buffalo) this.buffalo.receiveHandoff(HANDOFF_CALLS.TO_BUFFALO, s);
    });

    console.log("\n[CheetahCore] Five claws live. The Law:");
    Object.values(CHEETAH_LAW).forEach((l) => console.log("  " + l));
  }

  linkRhino(r: RhinoLike): void { this.rhino = r; }
  linkBuffalo(b: BuffaloLike): void { this.buffalo = b; }

  /** The hunt: sight, decide, act. */
  hunt(s: Sighting, action = "execute"): Decision {
    this.eye.watch(s.zone);
    this.shadow.moveTo(s.zone);
    const d = this.sprint.decide(s);
    switch (d) {
      case "STRIKE":
        this.claw.strike(s, action);
        break;
      case "ESCALATE_RHINO":
        this.bus.emit("escalate:rhino", s);
        break;
      case "HANDOFF_BUFFALO":
        this.bus.emit("handoff:buffalo", s);
        break;
      case "DISENGAGE":
        this.bus.emit("disengage", s.id, "cost too high — abandoning line");
        break;
      case "WATCH":
        break;
    }
    return d;
  }
}
