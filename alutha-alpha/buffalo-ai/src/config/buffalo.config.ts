import { Formation } from "../types";

/** Buffalo coordinates — the grazing grounds of Alutha Alpha. */
export const buffaloConfig = {
  herdName: "The Mark",
  stallVelocityThreshold: 1,      // below this = momentum dying
  lowMoraleThreshold: 40,         // Long March intervenes
  defaultFormation: "GRAZING_LINE" as Formation,
  heartbeatMs: 5000,
};

export const BUFFALO_LAW = {
  DOMAIN: "Buffalo Law I — Operations, coordination, resource movement, collective execution are the herd's domain.",
  BOUNDARY: "Buffalo Law II — Security, threats, jail and recovery belong to the Rhino. The herd does not police the border.",
  HANDOFF: "Buffalo Law III — When the Rhino says 'threat contained', the herd moves.",
  SUPREMACY: "Buffalo Law IV — The Constitution stands above the herd, as it stands above the horn.",
} as const;
