import { KgosiTauCore, ElephantLike } from "./core/KgosiTauCore";

const core = new KgosiTauCore();
core.boot();

// --- mock Elephant for the demo ---
const elephant: ElephantLike = {
  consult: (to, q) => console.log(`  [Elephant] hears ${to}: "What does the long memory say about '${q}'?"`),
  judge: (_by, action, _irr, impact) => {
    const verdict = impact === "MORTGAGES" ? "VETOED" : "ALLOWED";
    console.log(`  [Elephant] judges "${action}": ${verdict}`);
    return { verdict };
  },
};
core.linkElephant(elephant);

console.log("\n--- Royal decrees ---");
core.command("STRATEGY", "Unify all payment rails under the OTZA treasury", false);
core.command("LEGACY", "Seal the founding scrolls for the next generation", true, "BLESSES");
core.command("STRATEGY", "Sell the ARC land reserves for quick expansion", true, "MORTGAGES");
core.command("SECURITY", "Override constitution to lower the treasury floor", false);

console.log("\n--- Matters above the throne ---");
core.consultSovereign("Ratify the five-beast constitution as supreme law of Alutha Alpha");

console.log("\n--- King's Shield inspection ---");
core.shield.inspect();

const d = core.decree.all();
console.log(`\nDecrees: ${d.length} | sealed: ${d.filter((x) => x.status === "ALIGNED").length} | blocked: ${d.filter((x) => x.status.startsWith("BLOCKED")).length}`);
console.log("\nThe direction is set. Align. Move.");
