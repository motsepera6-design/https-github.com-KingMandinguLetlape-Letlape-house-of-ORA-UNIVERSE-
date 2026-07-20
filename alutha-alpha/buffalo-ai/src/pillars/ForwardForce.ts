import { BasePillar } from "./BasePillar";
import { HerdBus } from "../core/HerdBus";
import { MomentumReport } from "../types";
import { buffaloConfig } from "../config/buffalo.config";

/**
 * Forward Force — the Momentum Engine.
 * Detects dying movement and restarts it. Stagnation is the only enemy
 * the Buffalo charges without waiting for the Rhino.
 */
export class ForwardForce extends BasePillar {
  private projects = new Map<string, MomentumReport>();

  constructor(bus: HerdBus) {
    super("FORWARD_FORCE", "Forward Force", bus);
  }

  track(project: string, velocity: number): MomentumReport {
    const r: MomentumReport = {
      project,
      velocity,
      stalled: velocity < buffaloConfig.stallVelocityThreshold,
      lastMovementAt: Date.now(),
    };
    this.projects.set(project, r);
    if (r.stalled) {
      this.log(`"${project}" is dying on its feet — velocity ${velocity}. Momentum Lock engaging.`);
      this.bus.emit("momentum:stalled", r);
    }
    return r;
  }

  restartMomentum(project: string): void {
    const r = this.projects.get(project);
    if (r) { r.velocity = 5; r.stalled = false; r.lastMovementAt = Date.now(); }
    this.log(`"${project}" kicked back into motion. The herd does not graze in a graveyard.`);
    this.bus.emit("momentum:restarted", project);
  }

  stalledCount(): number {
    return [...this.projects.values()].filter((p) => p.stalled).length;
  }

  activeCount(): number { return this.projects.size; }
}
