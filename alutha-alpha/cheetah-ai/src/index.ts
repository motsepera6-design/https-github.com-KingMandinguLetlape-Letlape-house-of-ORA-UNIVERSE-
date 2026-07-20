import { CheetahCore } from "./core/CheetahCore";

const core = new CheetahCore();
core.boot();

// --- mock beast neighbours for the demo ---
core.linkRhino({
  receiveEscalation: (call, s) =>
    console.log(`  [Rhino] hears: "${call}" — horn turning toward ${s.zone}`),
});
core.linkBuffalo({
  receiveHandoff: (call, s) =>
    console.log(`  [Buffalo] hears: "${call}" — herd moving to ${s.zone}`),
});

const run = (label: string, zone: string, kind: "OPPORTUNITY" | "THREAT", desc: string, opts = {}) => {
  console.log(`\n--- ${label} ---`);
  const s = core.eye.scan(zone, kind, desc, opts);
  console.log(`decision: ${core.hunt(s)}`);
};

run("Light opportunity (Law I)", "payments", "OPPORTUNITY", "quick fee arbitrage window",
  { value: 45, estimatedCostMs: 500 });
run("Heavy threat (Law II)", "treasury", "THREAT", "coordinated drain attempt",
  { weight: "HEAVY", reversible: false, value: 90, estimatedCostMs: 2000 });
run("Sustained opening (Law III)", "jobhub-growth", "OPPORTUNITY", "sign-up wave needs weeks of nurture",
  { sustained: true, value: 50, estimatedCostMs: 3000 });
run("Over-long run (Law IV)", "deep-audit", "OPPORTUNITY", "month-long forensic crawl",
  { value: 55, estimatedCostMs: 120000 });

console.log(`\nSprintCore loops: ${core.sprint.loopCount()} | KillingClaw strikes: ${core.claw.strikeCount()} | DustTrail marks: ${core.trail.size()}`);
console.log("DustTrail (last 6):");
core.trail.recent(6).forEach((m) => console.log(`  [${m.kind}] ${m.zone} — ${m.note}`));
console.log("\nThe Cheetah runs ahead of the horn and the herd.");
