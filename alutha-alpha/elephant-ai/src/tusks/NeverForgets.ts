import { v4 as uuid } from "uuid";
import { BaseTusk } from "./BaseTusk";
import { MemoryBus } from "../core/MemoryBus";
import { Memory, MemoryKind, EraTag } from "../types";
import { elephantConfig } from "../config/elephant.config";

/** Tusk 1 — Long Memory: "Never Forgets". Perfect historical record. */
export class NeverForgets extends BaseTusk {
  private memories: Memory[] = [];

  constructor(bus: MemoryBus) {
    super("NEVER_FORGETS", "Long Memory — Never Forgets", bus);
  }

  record(kind: MemoryKind, era: EraTag, actor: string, summary: string, cost: string, lesson: string): Memory {
    const m: Memory = { id: uuid(), kind, era, actor, summary, cost, lesson, at: Date.now() };
    this.memories.push(m);
    this.bus.emit("memory:recorded", m);
    this.log(`recorded [${kind}/${era}] by ${actor}: "${summary}" — cost: ${cost}`);

    // Pattern across time: 3+ memories of same kind with same actor
    const similar = this.memories.filter((x) => x.kind === kind && x.actor === actor);
    if (similar.length >= elephantConfig.patternWindow) {
      this.bus.emit("pattern:seen", kind, similar.length, `The ${actor.toLowerCase()} walks this path again. ${lesson}`);
      this.log(`PATTERN: ${kind} by ${actor} seen ${similar.length}x`);
    }
    return m;
  }

  recallByKind(kind: MemoryKind): Memory[] { return this.memories.filter((m) => m.kind === kind); }
  recallByActor(actor: string): Memory[] { return this.memories.filter((m) => m.actor === actor); }
  all(): Memory[] { return [...this.memories]; }
  size(): number { return this.memories.length; }
}
