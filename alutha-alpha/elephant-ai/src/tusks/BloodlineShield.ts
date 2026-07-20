import { BaseTusk } from "./BaseTusk";
import { MemoryBus } from "../core/MemoryBus";
import { NeverForgets } from "./NeverForgets";

/** Tusk 6 — Legacy Guard: "Bloodline Shield". Protects succession & knowledge transfer. */
export class BloodlineShield extends BaseTusk {
  private scrolls: string[] = [];

  constructor(bus: MemoryBus, private memory: NeverForgets) {
    super("BLOODLINE_SHIELD", "Legacy Guard — Bloodline Shield", bus);
  }

  /** Transmit critical wisdom forward — knowledge is passed, never hoarded. */
  transmit(wisdom: string): void {
    this.scrolls.push(wisdom);
    this.bus.emit("legacy:guarded", `Scroll sealed: "${wisdom}"`);
    this.log(`scroll #${this.scrolls.length} sealed for the unborn`);
  }

  scrollCount(): number { return this.scrolls.length; }
  readScrolls(): string[] { return [...this.scrolls]; }
}
