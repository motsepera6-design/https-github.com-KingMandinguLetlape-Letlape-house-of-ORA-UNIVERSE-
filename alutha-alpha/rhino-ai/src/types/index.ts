/**
 * Rhino AI — shared types.
 * "Everything must have its own land." These types are the survey pegs.
 */

export type ThreatLevel = "GRAZING" | "ALERT" | "STAMPEDE" | "RED_MODE";

export interface ThreatEvent {
  id: string;
  source: string;
  target: string;
  description: string;
  level: ThreatLevel;
  detectedAt: number;
  metadata?: Record<string, unknown>;
}

export interface EnforcementAction {
  id: string;
  horn: string;
  action: string;
  target: string;
  reason: string;
  constitutionalBasis: string;
  executedAt: number;
}

export interface ChargeOrder {
  target: string;
  reason: string;
  issuedAt: number;
  participatingHorns: string[];
}

export interface RecoveryRequest {
  id: string;
  asset: string;
  channel: RecoveryChannelKind;
  legalBasis: string;      // NON-NEGOTIABLE: no legal basis, no recovery
  requestedBy: string;
  requestedAt: number;
}

export type RecoveryChannelKind =
  | "COURT_ORDER"
  | "BANK_DISPUTE"
  | "REGISTRAR_UDRP"
  | "PLATFORM_APPEAL"
  | "LAW_ENFORCEMENT";

export interface AgentStatus {
  name: string;
  title: string;
  online: boolean;
  patrolsCompleted: number;
  lastHeartbeat: number;
}

export interface RhinoConfig {
  territory: string;
  treasury: string;
  deepScentThreshold: number;
  chargeMinHorns: number;
  heartbeatMs: number;
}
