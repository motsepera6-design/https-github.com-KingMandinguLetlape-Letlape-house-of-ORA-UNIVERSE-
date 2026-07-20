/** Elephant coordinates — deep memory & generational wisdom. */

export const elephantConfig = {
  generationsWeighed: 7,        // score decisions across 3-7 generations
  minGenerationsWeighed: 3,
  patternWindow: 3,             // 3+ similar memories = a pattern
  vetoRequiresIrreversible: false, // Elephant may veto even reversible acts that mortgage the future
};

export const ELEPHANT_LAW = {
  REMEMBER: "Elephant Law I — Nothing of importance is ever lost.",
  VETO: "Elephant Law II — The Generational Veto halts any action that mortgages tomorrow for today.",
  LISTEN: "Elephant Law III — When Elephant speaks on memory or precedent, the others must listen before acting.",
  LEGACY: "Elephant Law IV — On legacy, succession, and irreversible decisions, Elephant may not be ignored.",
  SUPREMACY: "Elephant Law V — Elephant remains under the Sovereign and Mandingu constitutional law.",
} as const;

export const MEMORY_SPEECH = {
  ASK: "What does the long memory say?",
  ANSWER: "This path was walked before. Here is what it cost.",
  TO_SOVEREIGN: "The children will inherit this.",
} as const;
