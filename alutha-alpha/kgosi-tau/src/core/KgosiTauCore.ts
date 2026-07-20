import { ThroneBus } from "./ThroneBus";
import { ThroneFire } from "../manes/ThroneFire";
import { IronHeart } from "../manes/IronHeart";
import { HighDecree } from "../manes/HighDecree";
import { KingsShield } from "../manes/KingsShield";
import { OneBlood } from "../manes/OneBlood";
import { KGOSI_LAW, ROYAL_SPEECH, kgosiConfig } from "../config/kgosi.config";
import { RoyalDecree, DecreeDomain } from "../types";

/** The long memory — consulted before irreversible decrees (Kgosi Law II). */
export interface ElephantLike {
  consult(to: string, question: string): unknown;
  judge(proposedBy: string, action: string, irreversible: boolean,
        impact: "BLESSES" | "NEUTRAL" | "MORTGAGES", rationale: string): { verdict: string };
}

const BANNER = [
  "   __  ______ ______ ____  ____   ________  __",
  "  / //_// ____// __ \\/ __/ / / /  /_  __/ / / /",
  " / ,<  / / __ / / / /\\ \  / / /    / / / / / / ",
  "/ /| |/ /_/ // /_/ /___/ // /___  / / / /_/ /  ",
  "/_/ |_|\\____/\\____//____/ \\____/ /_/  \\____/   ",
  "   KGOSI TAU — Royal Authority & Sovereign Will",
].join("\n");

const CONSTITUTIONAL_TERMS = ["treasury floor", "30%", "1b cap", "override constitution", "soulbound"];

/**
 * KgosiTauCore — the lion on the koppie.
 * Highest AI authority. Fully subordinate to Papa Kgosi and Mandingu law.
 */
export class KgosiTauCore {
  readonly bus = new ThroneBus();
  readonly fire = new ThroneFire(this.bus);
  readonly heart = new IronHeart(this.bus);
  readonly decree = new HighDecree(this.bus);
  readonly shield: KingsShield;
  readonly unity = new OneBlood(this.bus);

  private elephant: ElephantLike | null = null;

  constructor() {
    this.shield = new KingsShield(this.bus, this.heart);
  }

  boot(): void {
    console.log(BANNER);
    this.fire.boot();
    this.heart.boot();
    this.decree.boot();
    this.shield.boot();
    this.unity.boot();
    this.fire.ignite();
    console.log("\n[KgosiTauCore] Five manes burning. The Law:");
    Object.values(KGOSI_LAW).forEach((l) => console.log("  " + l));
  }

  linkElephant(e: ElephantLike): void { this.elephant = e; }

  /**
   * Issue a royal decree. Laws are enforced in order:
   * V (constitution) → II (Elephant consult) → seal & align (IV).
   */
  command(domain: DecreeDomain, command: string, irreversible = false,
          impact: "BLESSES" | "NEUTRAL" | "MORTGAGES" = "NEUTRAL"): RoyalDecree {
    const d = this.decree.draft(domain, command, irreversible);

    // Law V — constitution may never be overridden
    const lower = command.toLowerCase();
    if (CONSTITUTIONAL_TERMS.some((t) => lower.includes(t) && lower.includes("override"))) {
      this.decree.block(d, `Mandingu constitutional law — ${kgosiConfig.lawOverrideAttempts}`);
      return d;
    }

    // Law II — irreversible decrees must hear Elephant first
    if (irreversible && kgosiConfig.irreversibleRequiresElephant) {
      console.log(`  [KGOSI_TAU] ${ROYAL_SPEECH.TO_ELEPHANT}`);
      this.bus.emit("elephant:consulted", command);
      if (this.elephant) {
        d.elephantConsulted = true;
        this.elephant.consult("KGOSI_TAU", command);
        const judgment = this.elephant.judge("KGOSI_TAU", command, irreversible, impact, "royal decree");
        if (judgment.verdict === "VETOED") {
          this.decree.block(d, "Elephant Generational Veto");
          return d;
        }
      }
    }

    // Law IV — seal and align the pride
    if (this.heart.lock(command)) {
      this.decree.seal(d);
      this.unity.align(command);
    } else {
      this.decree.block(d, "courage faltering — realm not ready");
    }
    return d;
  }

  /** Matters above AI authority rise to the human Sovereign (Kgosi Law I). */
  consultSovereign(matter: string): void {
    this.bus.emit("sovereign:consulted", matter);
    console.log(`  [KGOSI_TAU] rises to Papa Kgosi: "${matter}" — the Sovereign's word is final.`);
  }
}
