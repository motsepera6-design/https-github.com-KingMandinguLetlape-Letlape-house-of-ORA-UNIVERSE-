import { EventEmitter } from "eventemitter3";
import { ThreatEvent, EnforcementAction, ChargeOrder } from "../types";

/**
 * EventBus — the Rhino's nervous system.
 * Every horn hears every signal that travels the land.
 */
export interface RhinoEventMap {
  "threat:detected": (e: ThreatEvent) => void;
  "threat:escalated": (e: ThreatEvent) => void;
  "enforcement:executed": (a: EnforcementAction) => void;
  "charge:ordered": (o: ChargeOrder) => void;
  "agent:heartbeat": (name: string) => void;
  "tars:recovery": (id: string) => void;
  "redmode:engaged": (reason: string) => void;
}

export class EventBus {
  private readonly bus = new EventEmitter();

  on<K extends keyof RhinoEventMap>(event: K, fn: RhinoEventMap[K]): void {
    this.bus.on(event as string, fn as (...args: unknown[]) => void);
  }

  emit<K extends keyof RhinoEventMap>(event: K, ...args: Parameters<RhinoEventMap[K]>): void {
    this.bus.emit(event as string, ...args);
  }
}
