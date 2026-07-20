import { EventEmitter } from "eventemitter3";
import { HerdMember, MomentumReport, ResourceFlow, MarchEntry, Formation } from "../types";

/**
 * HerdBus — the low rumble that keeps a thousand buffalo moving as one.
 */
export interface BuffaloEventMap {
  "herd:memberJoined": (m: HerdMember) => void;
  "herd:formation": (f: Formation) => void;
  "momentum:stalled": (r: MomentumReport) => void;
  "momentum:restarted": (project: string) => void;
  "resource:flow": (f: ResourceFlow) => void;
  "march:entry": (e: MarchEntry) => void;
  "charge:support": (target: string) => void;
  "rhino:allClear": (note: string) => void;
}

export class HerdBus {
  private readonly bus = new EventEmitter();

  on<K extends keyof BuffaloEventMap>(event: K, fn: BuffaloEventMap[K]): void {
    this.bus.on(event as string, fn as (...args: unknown[]) => void);
  }

  emit<K extends keyof BuffaloEventMap>(event: K, ...args: Parameters<BuffaloEventMap[K]>): void {
    this.bus.emit(event as string, ...args);
  }
}
