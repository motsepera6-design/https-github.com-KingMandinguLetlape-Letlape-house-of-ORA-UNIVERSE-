import { EventEmitter } from "eventemitter3";
import { Memory, VetoRequest, VetoDecision, Counsel } from "../types";

/** MemoryBus — the quiet river beneath the kingdom. */
export interface ElephantEventMap {
  "memory:recorded": (m: Memory) => void;
  "pattern:seen": (kind: string, count: number, lesson: string) => void;
  "veto:requested": (r: VetoRequest) => void;
  "veto:decided": (d: VetoDecision) => void;
  "counsel:given": (c: Counsel) => void;
  "legacy:guarded": (note: string) => void;
}

export class MemoryBus {
  private readonly bus = new EventEmitter();

  on<K extends keyof ElephantEventMap>(event: K, fn: ElephantEventMap[K]): void {
    this.bus.on(event as string, fn as (...args: unknown[]) => void);
  }

  emit<K extends keyof ElephantEventMap>(event: K, ...args: Parameters<ElephantEventMap[K]>): void {
    this.bus.emit(event as string, ...args);
  }
}
