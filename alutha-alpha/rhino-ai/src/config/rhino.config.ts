import { RhinoConfig } from "../types";

/** The Rhino's home range. Constitutional coordinates — Mandingu Network v3.0. */
export const rhinoConfig: RhinoConfig = {
  territory: "ARC Sovereign Land (LandDeed721)",
  treasury: "OTZA Treasury (1B cap · >=30% royalty floor)",
  deepScentThreshold: 3,
  chargeMinHorns: 3,
  heartbeatMs: 5000,
};

export const CONSTITUTIONAL_ARTICLES = {
  LAND: "Article I - Everything must have its own land.",
  TREASURY: "Article II - The Treasury floor is 30%. It does not bend.",
  SUPREMACY: "Article III - The Constitution is supreme over every agent.",
  RECOVERY: "Article IV - Recovery walks only through official legal channels.",
} as const;
