import { HerdBus } from "./HerdBus";
import { buffaloConfig, BUFFALO_LAW } from "../config/buffalo.config";
import { Formation, HerdPulse } from "../types";
import { HerdMaster } from "../pillars/HerdMaster";
import { ForwardForce } from "../pillars/ForwardForce";
import { BloodAndGrain } from "../pillars/BloodAndGrain";
import { HerdWall } from "../pillars/HerdWall";
import { LongMarch } from "../pillars/LongMarch";
import { TrailBlazer } from "../pillars/TrailBlazer";

const BANNER = String.raw`
  ██████╗ ██╗   ██╗███████╗███████╗ █████╗ ██╗      ██████╗
  ██╔══██╗██║   ██║██╔════╝██╔════╝██╔══██╗██║     ██╔═══██╗
  ██████╔╝██║   ██║█████╗  █████╗  ███████║██║     ██║   ██║
  ██╔══██╗██║   ██║██╔══╝  ██╔══╝  ██╔══██║██║     ██║   ██║
  ██████╔╝╚██████╔╝██║     ██║     ██║  ██║███████╗╚██████╔╝
  ╚═════╝  ╚═════╝ ╚═╝     ╚═╝     ╚═╝  ╚═╝╚══════╝ ╚═════╝
   ALUTHA ALPHA · COLLECTIVE STRENGTH & MOMENTUM · THE MARK
`;

/** Minimal structural interface — Buffalo listens to the Rhino, never commands it. */
export interface RhinoLike {
  onThreatContained(cb: (note: string) => void): void;
}

/**
 * BuffaloCore — the herd that builds and carries the empire forward.
 * Enduring. Coordinated. Unstoppable in motion.
 */
export class BuffaloCore {
  private readonly bus = new HerdBus();

  readonly herdMaster = new HerdMaster(this.bus);
  readonly forwardForce = new ForwardForce(this.bus);
  readonly bloodAndGrain = new BloodAndGrain(this.bus);
  readonly herdWall = new HerdWall(this.bus);
  readonly longMarch = new LongMarch(this.bus);
  readonly trailBlazer = new TrailBlazer(this.bus);

  private formation: Formation = buffaloConfig.defaultFormation;

  boot(): void {
    console.log(BANNER);
    console.log("  The herd lifts its head. A thousand hooves. One direction.");
    console.log(`  Herd: ${buffaloConfig.herdName}`);
    console.log(`  ${BUFFALO_LAW.DOMAIN}`);
    console.log("  ── THE SIX PILLARS RISE ──");
    [this.herdMaster, this.forwardForce, this.bloodAndGrain, this.herdWall, this.longMarch, this.trailBlazer]
      .forEach((p) => p.boot());
    this.bus.on("momentum:stalled", (r) => {
      console.log(`  [MOMENTUM LOCK] "${r.project}" stalled — Forward Force restarting.`);
      this.forwardForce.restartMomentum(r.project);
    });
    console.log("  ── BUFFALO AI OPERATIONAL ──\n");
  }

  /** THE HANDOFF — Rhino says "threat contained", Buffalo says "herd, move." */
  linkRhino(rhino: RhinoLike): void {
    rhino.onThreatContained((note: string) => {
      console.log(`  [HANDOFF] Rhino signals: "${note}".`);
      console.log("  [HANDOFF] Buffalo answers: HERD, MOVE.");
      this.bus.emit("rhino:allClear", note);
      this.setFormation("ADVANCE_WEDGE");
    });
    console.log("  [LINK] Rhino ↔ Buffalo protocol bound. The horn guards, the herd builds.");
  }

  setFormation(f: Formation): void {
    this.formation = f;
    console.log(`  [FORMATION] The herd shifts into ${f}.`);
    this.bus.emit("herd:formation", f);
  }

  /** Unified Charge Support — the herd's weight behind the Rhino's horn. */
  supportRhinoCharge(target: string): void {
    this.herdWall.formWall(`supporting the Rhino's charge on ${target}`);
    this.herdWall.supportCharge(target);
  }

  pulse(): HerdPulse {
    const p = this.herdMaster.pulse();
    return {
      totalStrength: p.totalStrength,
      averageMorale: p.averageMorale,
      activeCampaigns: this.forwardForce.activeCount(),
      stalledCampaigns: this.forwardForce.stalledCount(),
      formation: this.formation,
    };
  }
}
