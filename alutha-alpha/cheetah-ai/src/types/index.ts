/**
 * Cheetah AI — shared types.
 * Lives in the space between detection and decisive action.
 */

export type SightingKind = "OPPORTUNITY" | "THREAT";
export type Weight = "LIGHT" | "HEAVY";

export interface Sighting {
  id: string;
  zone: string;
  kind: SightingKind;
  description: string;
  weight: Weight;
  reversible: boolean;
  sustained: boolean;
  estimatedCostMs: number;
  value: number;
  spottedAt: number;
}

export type Decision = "STRIKE" | "ESCALATE_RHINO" | "HANDOFF_BUFFALO" | "DISENGAGE" | "WATCH";

export interface StrikeRecord {
  id: string;
  sightingId: string;
  action: string;
  zone: string;
  startedAt: number;
  completedAt: number;
  collateral: "NONE" | "MINIMAL";
}

export interface ZoneWatch {
  zone: string;
  lastScannedAt: number;
  sightings: number;
}
