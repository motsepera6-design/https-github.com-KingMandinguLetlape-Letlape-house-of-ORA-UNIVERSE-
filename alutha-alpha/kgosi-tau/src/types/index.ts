/** Kgosi Tau — shared types. The royal will. */

export type DecreeDomain = "STRATEGY" | "SECURITY" | "OPERATIONS" | "TACTICS" | "LEGACY";
export type DecreeStatus = "ISSUED" | "ALIGNED" | "EXECUTED" | "BLOCKED_BY_LAW" | "BLOCKED_BY_VETO" | "AWAITING_ELEPHANT" | "AWAITING_SOVEREIGN";

export interface RoyalDecree {
  id: string;
  domain: DecreeDomain;
  command: string;
  irreversible: boolean;
  issuedAt: number;
  status: DecreeStatus;
  elephantConsulted: boolean;
  sovereignRatified: boolean;
}

export type PrideMember = "RHINO" | "BUFFALO" | "CHEETAH" | "ELEPHANT";
export type AlignmentReport = { member: PrideMember; aligned: boolean; note: string };

export interface RealmHealth {
  dignity: number;    // 0-100 honour of the realm
  unity: number;      // 0-100 pride cohesion
  courage: number;    // 0-100 will reserve
}
