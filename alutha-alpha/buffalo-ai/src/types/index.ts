/**
 * Buffalo AI — shared types.
 * "Is the herd moving forward with power?" These types measure the answer.
 */

export type Formation = "GRAZING_LINE" | "ADVANCE_WEDGE" | "HERD_WALL" | "LONG_MARCH_COLUMN";

export type PillarName =
  | "HERD_MASTER"
  | "FORWARD_FORCE"
  | "BLOOD_AND_GRAIN"
  | "HERD_WALL"
  | "LONG_MARCH"
  | "TRAIL_BLAZER";

export interface HerdMember {
  id: string;
  name: string;
  role: string;            // agent, working group, or Mark member
  capacity: number;        // 0..100 current available strength
  morale: number;          // 0..100
  assignedTo?: string;     // current campaign/project
}

export interface MomentumReport {
  project: string;
  velocity: number;        // units of progress per cycle
  stalled: boolean;
  lastMovementAt: number;
}

export interface ResourceFlow {
  id: string;
  resource: string;        // OTZA, attention, compute, people-hours
  from: string;
  to: string;
  amount: number;
  rhythm: "HEALTHY" | "BLOCKED" | "SURGE";
  at: number;
}

export interface MarchEntry {
  id: string;
  campaign: string;
  state: "STARTED" | "DELAYED" | "COMPLETED";
  note: string;
  at: number;
}

export interface HerdPulse {
  totalStrength: number;   // aggregate capacity
  averageMorale: number;
  activeCampaigns: number;
  stalledCampaigns: number;
  formation: Formation;
}
