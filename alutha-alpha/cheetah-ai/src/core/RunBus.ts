import { EventEmitter } from "eventemitter3";
import { Sighting, StrikeRecord, Decision } from "../types";

/** RunBus — the Cheetah's nerve. Quiet until it moves. */
export interface CheetahEventMap {
  "sighting:made": (s: Sighting) => void;
  "decision:made": (s: Sighting, d: Decision) => void;
  "strike:executed": (r: StrikeRecord) => void;
  "escalate:rhino": (s: Sighting) => void;
  "handoff:buffalo": (s: Sighting) => void;
  "disengage": (sightingId: string, reason: string) => void;
  "precharge:alert": (s: Sighting) => void;
}

export class RunBus {
  private readonly bus = new EventEmitter();

  on<K extends keyof CheetahEventMap>(event: K, fn: CheetahEventMap[K]): void {
    this.bus.on(event as string, fn as (...args: unknown[]) => void);
  }

  emit<K extends keyof CheetahEventMap>(event: K, ...args: Parameters<CheetahEventMap[K]>): void {
    this.bus.emit(event as string, ...args);
  }
}
