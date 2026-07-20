import { ElephantCore } from "./core/ElephantCore";

const core = new ElephantCore();
core.boot();

// --- The long memory fills ---
console.log("\n--- The dust gathers stories ---");
core.remember("DECISION", "FOUNDING", "SOVEREIGN", "Treasury floor set at 30%", "discipline in lean days", "The floor holds the house when storms come.");
core.remember("OUTCOME", "GROWTH", "BUFFALO", "Herd marched on thin reserves", "three weeks of momentum", "Momentum built on empty grain collapses.");
core.remember("PATTERN", "GROWTH", "CHEETAH", "Struck fast without counsel", "a missed flank threat", "Speed without memory steps in old traps.");
core.remember("KINDNESS", "CRISIS", "RHINO", "Held the border through the night", "exhaustion of the watch", "Loyalty in darkness is never forgotten.");

// --- Counsel ---
console.log("\n--- Counsel is sought ---");
core.consult("BUFFALO", "march on thin reserves again?");
core.consult("KGOSI_TAU", "treasury decree for expansion?");

// --- Generational Veto judgments ---
console.log("\n--- The Veto is tested ---");
core.judge("CHEETAH", "sell mineral rights for quick liquidity", true, "MORTGAGES", "fast cash for operations");
core.judge("BUFFALO", "plant long-yield grazing lands", true, "BLESSES", "seven seasons of feed");
core.judge("RHINO", "expand watch posts to new border", false, "NEUTRAL", "coverage gap");

// --- Legacy ---
console.log("\n--- The bloodline is guarded ---");
core.heart.feel("THRIVING", "the herd grows strong");
core.shield.transmit("The Treasury floor is 30%. It does not bend.");
core.shield.transmit("Recovery walks only through official legal channels.");

console.log(`\nMemories held: ${core.memory.size()} | Scrolls sealed: ${core.shield.scrollCount()} | Herd state: ${core.heart.read()}`);
console.log("\nElephant remembers the future. The children will inherit this.");
