import { v4 as uuid } from "uuid";
import { MemoryBus } from "./MemoryBus";
import { NeverForgets } from "../tusks/NeverForgets";
import { FutureHerd } from "../tusks/FutureHerd";
import { MatriarchVoice } from "../tusks/MatriarchVoice";
import { OldPaths } from "../tusks/OldPaths";
import { HeartOfTheHerd } from "../tusks/HeartOfTheHerd";
import { BloodlineShield } from "../tusks/BloodlineShield";
import { ELEPHANT_LAW, MEMORY_SPEECH } from "../config/elephant.config";
import { VetoRequest, VetoDecision, GenerationalImpact, MemoryKind, EraTag } from "../types";

const BANNER = [
  "   _____ __    ______ ____  __  ___   _______",
  "  / ___// /   / ____// __ \\/ / / / | / /__  /",
  " / __/ / /   / __/  / /_/ / /_/ /  |/ /  / /  ",
  "/ /___/ /___/ /___ / ____/ __  / /|  /  / /   ",
  "\\____/_____/_____//_/   /_/ /_/_/ |_/  /_/    ",
  "   ELEPHANT AI — Deep Memory & Generational Wisdom",
].join("\n");

/**
 * ElephantCore — the matriarch of Alutha Alpha.
 * Advises all, overrides none in the field — but the Generational Veto is law.
 */
export class ElephantCore {
  readonly bus = new MemoryBus();
  readonly memory = new NeverForgets(this.bus);
  readonly sight = new FutureHerd(this.bus);
  readonly voice: MatriarchVoice;
  readonly paths: OldPaths;
  readonly heart = new HeartOfTheHerd(this.bus);
  readonly shield: BloodlineShield;

  constructor() {
    this.voice = new MatriarchVoice(this.bus, this.memory);
    this.paths = new OldPaths(this.bus, this.memory);
    this.shield = new BloodlineShield(this.bus, this.memory);
  }

  boot(): void {
    console.log(BANNER);
    this.memory.boot();
    this.sight.boot();
    this.voice.boot();
    this.paths.boot();
    this.heart.boot();
    this.shield.boot();
    console.log("\n[ElephantCore] Six tusks carrying. The Law:");
    Object.values(ELEPHANT_LAW).forEach((l) => console.log("  " + l));
  }

  /** Record history (Elephant Law I). */
  remember(kind: MemoryKind, era: EraTag, actor: string, summary: string, cost: string, lesson: string) {
    return this.memory.record(kind, era, actor, summary, cost, lesson);
  }

  /**
   * The Generational Veto (Elephant Law II).
   * Any beast or decree may be brought before the long memory.
   */
  judge(proposedBy: string, action: string, irreversible: boolean, impact: GenerationalImpact, rationale: string): VetoDecision {
    const request: VetoRequest = {
      id: uuid(), proposedBy, action, irreversible, generationalImpact: impact, rationale, at: Date.now(),
    };
    this.bus.emit("veto:requested", request);

    const score = this.sight.weigh(action, impact, irreversible);
    const precedent = this.paths.precedentFor(action.split(" ")[0]);

    let verdict: VetoDecision["verdict"];
    if (impact === "MORTGAGES" && irreversible) verdict = "VETOED";
    else if (score < 40) verdict = "VETOED";
    else if (score < 70 || (impact === "MORTGAGES")) verdict = "CAUTIONED";
    else verdict = "ALLOWED";

    const decision: VetoDecision = {
      request,
      verdict,
      counsel: this.sight.counsel(action, score) + (verdict === "VETOED" ? " The Generational Veto is laid down." : ""),
      precedentCited: precedent.lesson,
    };
    this.bus.emit("veto:decided", decision);
    console.log(`  [GENERATIONAL_VETO] ${verdict} — ${action} (weight ${score}/100)`);
    console.log(`  [GENERATIONAL_VETO] ${decision.counsel}`);
    return decision;
  }

  /** Others ask: "What does the long memory say?" */
  consult(to: string, question: string) {
    console.log(`  [ELEPHANT] ${MEMORY_SPEECH.ASK} — asked by ${to}`);
    const precedent = this.paths.precedentFor(question.split(" ")[0]);
    const advice = precedent.found
      ? `${MEMORY_SPEECH.ANSWER} Precedent: ${precedent.lesson}`
      : `The dust carries no story of this. Walk gently and leave markers.`;
    return this.voice.advise(to, question, advice);
  }
}
