/** Cheetah coordinates — the open run ahead of horn and herd. */
export const cheetahConfig = {
  maxCommitmentMs: 30_000,
  heavyValueThreshold: 60,
  maxZonesWatched: 12,
  dustTrailSize: 100,
};

export const CHEETAH_LAW = {
  SOLO: "Cheetah Law I — Act alone only on fast, lightweight, reversible actions.",
  HEAVY: "Cheetah Law II — Heavy force or permanent consequence escalates to the Rhino.",
  SUSTAINED: "Cheetah Law III — Sustained coordination hands over to the Buffalo.",
  NO_LONG_RUN: "Cheetah Law IV — Never start long-running or high-commitment processes.",
  SUPREMACY: "Cheetah Law V — Speed is never an excuse to break constitutional law.",
} as const;

export const HANDOFF_CALLS = {
  TO_RHINO: "Heavy scent. Need the horn.",
  TO_BUFFALO: "Path is open. Bring the herd.",
  TO_CHEETAH: "Scout ahead.",
} as const;
