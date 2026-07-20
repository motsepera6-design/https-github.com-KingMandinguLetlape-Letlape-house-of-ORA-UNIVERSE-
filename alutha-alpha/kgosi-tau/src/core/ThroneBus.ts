import { EventEmitter } from "eventemitter3";
import { RoyalDecree, AlignmentReport } from "../types";

/** ThroneBus — the fire at the center of the kraal. */
export interface ThroneEventMap {
  "decree:issued": (d: RoyalDecree) => void;
  "decree:aligned": (d: RoyalDecree) => void;
  "decree:blocked": (d: RoyalDecree, reason: string) => void;
  "pride:aligned": (reports: AlignmentReport[]) => void;
  "dignity:guarded": (note: string) => void;
  "sovereign:consulted": (matter: string) => void;
  "elephant:consulted": (matter: string) => void;
}

export class ThroneBus {
  private readonly bus = new EventEmitter();

  on<K extends keyof ThroneEventMap>(event: K, fn: ThroneEventMap[K]): void {
    this.bus.on(event as string, fn as (...args: unknown[]) => void);
  }

  emit<K extends keyof ThroneEventMap>(event: K, ...args: Parameters<ThroneEventMap[K]>): void {
    this.bus.emit(event as string, ...args);
  }
}
