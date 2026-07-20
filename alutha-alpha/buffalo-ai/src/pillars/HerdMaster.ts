import { v4 as uuid } from "uuid";
import { BasePillar } from "./BasePillar";
import { HerdBus } from "../core/HerdBus";
import { HerdMember } from "../types";

/**
 * Herd Master — coordinates members of The Mark, agents, and working groups.
 * Knows every buffalo by name, strength, and mood.
 */
export class HerdMaster extends BasePillar {
  private members = new Map<string, HerdMember>();

  constructor(bus: HerdBus) {
    super("HERD_MASTER", "Herd Master", bus);
  }

  join(name: string, role: string, capacity = 80, morale = 80): HerdMember {
    const m: HerdMember = { id: uuid(), name, role, capacity, morale };
    this.members.set(m.id, m);
    this.log(`${name} joins The Mark as ${role} — capacity ${capacity}, morale ${morale}.`);
    this.bus.emit("herd:memberJoined", m);
    return m;
  }

  assign(memberId: string, campaign: string): void {
    const m = this.members.get(memberId);
    if (!m) throw new Error("Unknown member of The Mark");
    m.assignedTo = campaign;
    this.log(`${m.name} assigned to "${campaign}". Shoulders to the wheel.`);
  }

  herdSize(): number { return this.members.size; }

  pulse(): { totalStrength: number; averageMorale: number } {
    const all = [...this.members.values()];
    if (all.length === 0) return { totalStrength: 0, averageMorale: 0 };
    return {
      totalStrength: all.reduce((s, m) => s + m.capacity, 0),
      averageMorale: Math.round(all.reduce((s, m) => s + m.morale, 0) / all.length),
    };
  }

  all(): HerdMember[] { return [...this.members.values()]; }
}
