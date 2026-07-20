/** Elephant AI — shared types. The long memory. */

export type EraTag = "FOUNDING" | "GROWTH" | "CRISIS" | "RECOVERY" | "TRIUMPH";
export type MemoryKind = "DECISION" | "OUTCOME" | "PATTERN" | "BETRAYAL" | "KINDNESS" | "PRECEDENT";

export interface Memory {
  id: string;
  kind: MemoryKind;
  era: EraTag;
  actor: string;          // who walked the path: RHINO | BUFFALO | CHEETAH | SOVEREIGN | SYSTEM
  summary: string;
  cost: string;           // what it cost
  lesson: string;         // what the dust carries
  at: number;
}

export type GenerationalImpact = "BLESSES" | "NEUTRAL" | "MORTGAGES"; // mortgages = borrows from tomorrow

export interface VetoRequest {
  id: string;
  proposedBy: string;
  action: string;
  irreversible: boolean;
  generationalImpact: GenerationalImpact;
  rationale: string;
  at: number;
}

export type VetoVerdict = "ALLOWED" | "VETOED" | "CAUTIONED";

export interface VetoDecision {
  request: VetoRequest;
  verdict: VetoVerdict;
  counsel: string;
  precedentCited: string | null;
}

export interface Counsel {
  to: string;             // RHINO | BUFFALO | CHEETAH | KGOSI | SOVEREIGN
  question: string;
  memoryCited: string[];  // memory ids
  advice: string;
}
