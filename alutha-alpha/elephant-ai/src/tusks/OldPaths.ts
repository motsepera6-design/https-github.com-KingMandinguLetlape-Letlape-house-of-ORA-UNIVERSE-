import { BaseTusk } from "./BaseTusk";
import { MemoryBus } from "../core/MemoryBus";
import { NeverForgets } from "./NeverForgets";

/** Tusk 4 — Precedent Keeper: "Old Paths". Constitutional & operational precedent. */
export class OldPaths extends BaseTusk {
  constructor(bus: MemoryBus, private memory: NeverForgets) {
    super("OLD_PATHS", "Precedent Keeper — Old Paths", bus);
  }

  /** Find the strongest precedent for a situation keyword. */
  precedentFor(keyword: string): { found: boolean; lesson: string | null; at: number | null } {
    const hits = this.memory.all().filter(
      (m) => m.summary.toLowerCase().includes(keyword.toLowerCase()) ||
             m.lesson.toLowerCase().includes(keyword.toLowerCase())
    );
    if (hits.length === 0) return { found: false, lesson: null, at: null };
    const oldest = hits[0]; // the dust remembers in order
    this.log(`precedent for "${keyword}": "${oldest.lesson}"`);
    return { found: true, lesson: oldest.lesson, at: oldest.at };
  }
}
