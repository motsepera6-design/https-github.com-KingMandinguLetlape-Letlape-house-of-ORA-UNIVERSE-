import { RhinoCore } from "./core/RhinoCore";

/**
 * Boot the Rhino. Then demonstrate the organism:
 * patrols, a charge, a lawful TARS recovery, and a refused unlawful one.
 */
const rhino = new RhinoCore();
rhino.boot();

// Patrol — the horns walk the land.
rhino.sentinel.patrol();
rhino.auditor.audit("OTZA Treasury");
rhino.vaultKeeper.sealCheck("Deep Vault 0x01");
rhino.oracle.foresee(24);

// The Charge — coordinated enforcement.
rhino.charge("unauthorized-scraper-7f3a", "Probing ARC deed registry without authority");

// TARS — lawful recovery walks through the gate.
rhino.tars.initiateRecovery(
  "globalai.co.za (domain)",
  "REGISTRAR_UDRP",
  "Registered trademark ownership + ZADNA ADR case ref ZA-2026-001",
  "Letlape Holdings"
);

// TARS — unlawful recovery is refused. Article IV stands.
try {
  rhino.tars.initiateRecovery("any-asset", "BACKDOOR" as never, "", "bad-actor");
} catch {
  console.log("  [TARS] Unlawful recovery attempt neutralized. The Rhino does not break fences.\n");
}

console.log("── STATUS ──────────────────────────────");
console.log(JSON.stringify(rhino.status(), null, 2));
