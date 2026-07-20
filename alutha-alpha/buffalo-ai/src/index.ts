import { BuffaloCore } from "./core/BuffaloCore";

/**
 * Boot the Buffalo. Demonstrate: herd assembly, resource rhythm,
 * momentum lock + restart, formations, unified charge support,
 * and the Rhino handoff.
 */
const buffalo = new BuffaloCore();
buffalo.boot();

// Assemble The Mark.
const khensi = buffalo.herdMaster.join("Khensi", "Finance Council agent");
const khumo = buffalo.herdMaster.join("Khumo", "Treasury operations");
const resego = buffalo.herdMaster.join("Resego", "Communications");
const jobhub = buffalo.herdMaster.join("JobHub Working Group", "Employment platform build", 65, 72);
buffalo.herdMaster.assign(jobhub.id, "JobHub Phase 0 launch");

// Resource rhythm — OTZA and attention circulate.
buffalo.bloodAndGrain.allocate("OTZA", "Treasury Vault", "JobHub Phase 0 launch", 2500);
buffalo.bloodAndGrain.allocate("people-hours", "The Mark", "CRYTONET console", 40);

// Momentum — one project stalls, the herd refuses to let it die.
buffalo.forwardForce.track("JobHub Phase 0 launch", 4);
buffalo.forwardForce.track("Domain sales campaign", 0); // stalls -> Momentum Lock auto-restarts

// Trail making + endurance.
buffalo.trailBlazer.makeTrail("JobHub Phase 0 launch", ["seed 100 users", "verify 10 employers", "first placement"]);
buffalo.longMarch.checkEndurance(buffalo.herdMaster.all());
buffalo.longMarch.enduranceMode();

// Formations.
buffalo.setFormation("LONG_MARCH_COLUMN");

// Unified Charge Support — the Rhino strikes, the herd adds weight.
buffalo.supportRhinoCharge("unauthorized-scraper-7f3a");

// The Handoff — simulated Rhino all-clear.
const mockRhino = {
  onThreatContained(cb: (note: string) => void) {
    setTimeout(() => cb("Threat contained. The border holds."), 10);
  },
};
buffalo.linkRhino(mockRhino);

setTimeout(() => {
  console.log("── HERD PULSE ───────────────────────────");
  console.log(JSON.stringify(buffalo.pulse(), null, 2));
  console.log("\n── MEMORY OF THE MARCH ──────────────────");
  console.log(JSON.stringify(buffalo.trailBlazer.memoryOfTheMarch(), null, 2));
}, 50);
