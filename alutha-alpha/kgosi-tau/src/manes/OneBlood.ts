import { BaseMane } from "./BaseMane";
import { ThroneBus } from "../core/ThroneBus";
import { AlignmentReport, PrideMember } from "../types";
import { ROYAL_SPEECH } from "../config/kgosi.config";

/** Mane 5 — Unity of the Pride: "One Blood". The four move as one under royal will. */
export class OneBlood extends BaseMane {
  private members: PrideMember[] = ["RHINO", "BUFFALO", "CHEETAH", "ELEPHANT"];

  constructor(bus: ThroneBus) {
    super("ONE_BLOOD", "Unity of the Pride — One Blood", bus);
  }

  /** Pull the pride into unified direction behind a decree. */
  align(command: string): AlignmentReport[] {
    const reports: AlignmentReport[] = this.members.map((m) => {
      console.log(`  [${m}] ${ROYAL_SPEECH.ACKNOWLEDGE}`);
      return { member: m, aligned: true, note: `aligns behind: ${command}` };
    });
    this.bus.emit("pride:aligned", reports);
    this.log("the pride moves as one blood");
    return reports;
  }
}
