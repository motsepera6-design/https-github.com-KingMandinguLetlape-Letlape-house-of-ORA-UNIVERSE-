import { v4 as uuid } from "uuid";
import { EventBus } from "../core/EventBus";
import { AgentStatus, ThreatEvent, EnforcementAction } from "../types";

/**
 * BaseAgent — one Horn of the Rhino.
 * Thick-skinned, sharp-sensed, sworn to the territory.
 */
export abstract class BaseAgent {
  readonly id: string = uuid();
  protected patrols = 0;
  protected lastHeartbeat = Date.now();

  constructor(
    public readonly name: string,
    public readonly title: string,
    protected readonly bus: EventBus
  ) {}

  /** The horn sounds its boot — territorial, ancient, unbending. */
  boot(): void {
    console.log(`  [HORN] ${this.name} — ${this.title} ... ONLINE. The land knows I am here.`);
    this.heartbeat();
  }

  heartbeat(): void {
    this.lastHeartbeat = Date.now();
    this.bus.emit("agent:heartbeat", this.name);
  }

  patrol(): void {
    this.patrols += 1;
    this.heartbeat();
    this.sense();
  }

  /** Deep Scent — each horn smells the wind its own way. */
  protected abstract sense(): void;

  protected raiseThreat(t: Omit<ThreatEvent, "id" | "detectedAt" | "source">): ThreatEvent {
    const event: ThreatEvent = {
      id: uuid(),
      source: this.name,
      detectedAt: Date.now(),
      ...t,
    };
    console.log(`  [SCENT] ${this.name} smells trouble at ${event.target}: ${event.description} [${event.level}]`);
    this.bus.emit("threat:detected", event);
    return event;
  }

  protected enforce(action: string, target: string, reason: string, constitutionalBasis: string): void {
    const record: EnforcementAction = {
      id: uuid(),
      horn: this.name,
      action,
      target,
      reason,
      constitutionalBasis,
      executedAt: Date.now(),
    };
    console.log(`  [HORN STRIKES] ${this.name}: ${action} against ${target} — ${reason}`);
    console.log(`      Constitutional basis: ${constitutionalBasis}`);
    this.bus.emit("enforcement:executed", record);
  }

  status(): AgentStatus {
    return {
      name: this.name,
      title: this.title,
      online: true,
      patrolsCompleted: this.patrols,
      lastHeartbeat: this.lastHeartbeat,
    };
  }
}
