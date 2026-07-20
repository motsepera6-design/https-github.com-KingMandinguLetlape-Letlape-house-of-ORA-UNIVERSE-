import { BaseTusk } from "./BaseTusk";
import { MemoryBus } from "../core/MemoryBus";
import { Counsel } from "../types";
import { NeverForgets } from "./NeverForgets";

/** Tusk 3 — Deep Counsel: "Matriarch Voice". Calm, weighty advice to beasts and Sovereign. */
export class MatriarchVoice extends BaseTusk {
  constructor(bus: MemoryBus, private memory: NeverForgets) {
    super("MATRIARCH_VOICE", "Deep Counsel — Matriarch Voice", bus);
  }

  advise(to: string, question: string, advice: string): Counsel {
    const cited = this.memory.all().slice(-3).map((m) => m.id);
    const c: Counsel = { to, question, memoryCited: cited, advice };
    this.bus.emit("counsel:given", c);
    this.log(`counsel to ${to}: "${advice}" (${cited.length} memories cited)`);
    return c;
  }
}
