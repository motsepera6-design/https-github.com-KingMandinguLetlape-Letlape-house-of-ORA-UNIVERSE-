# 🚀 QUICK START GUIDE - EMISSARY AUTONOMY

## Installation & Startup

### Step 1: Initialize System with Autonomy

```javascript
import { SystemBootstrapV2 } from './system/bootstrapV2.js';

// Initialize with default 5-second autonomy ticks
const { engine, bridge, dashboard } = await SystemBootstrapV2.initialize();

// System now running:
// - Emissaries automatically evolving
// - Autonomy loop ticking every 5 seconds
// - Dashboard monitoring in real-time
```

### Step 2: Access Emissaries

```javascript
// Get emissary with current autonomy state
const kamata = System.emissary('Kamata');
console.log(kamata);
// {
//   name: 'Kamata',
//   role: 'Emotional Intelligence',
//   energy: 73,
//   level: 2,
//   currentMood: 'ascended',
//   autonomousState: { ... }
// }
```

### Step 3: Analyze Assets with Live Autonomy

```javascript
// Emissary's mood/energy will influence the verdict
const analysis = await System.analyzeAssetThroughEmissary('Kamata', 'ORA-001');

console.log(analysis);
// {
//   emissary: 'Kamata',
//   emissaryEnergy: 73,
//   emissaryMood: 'ascended',
//   verdict: 'TRANSCENDENT HOLD',  // Influenced by current state!
//   autonomyInfluence: 1.32,
//   baseValuation: { score: 70 },
//   influencedValuation: { modifiedScore: 92 }
// }
```

---

## Key Commands

### Monitor Emissary States

```javascript
// Get all emissary states
System.run('getAllEmissaryStates')

// Get specific emissary state
System.run('getEmissaryState', 'Amata')

// Manual tick (normally automatic)
System.run('tickAllEmissaries')
```

### Dashboard Operations

```javascript
// Get real-time snapshot
Dashboard.getSnapshot()

// Get system metrics
Dashboard.getMetrics()

// Print ASCII dashboard
SystemBootstrapV2.printDashboard(Dashboard)

// Example metrics output:
// {
//   systemEnergy: 68,        // Average across all emissaries
//   systemLevel: 1.8,        // Average level
//   systemExperience: 156,   // Average experience
//   evolutionRate: 0.23,     // Actions per second
//   moodDistribution: { ascended: 1, balanced: 2, critical: 1 }
// }
```

### Event Triggering

```javascript
// Trigger event (causes emissaries to react)
System.triggerEvent('BEACON_ACTIVATED', { frequency: 432 })

// Create inquiry (deducts emissary energy)
System.createInquiry('ORA-001', { name: 'Buyer', offerPrice: 2500 })

// Activate sigil (boosts emissary energy)
System.activateSigil('Gamada')
```

### Beacon Control

```javascript
// Activate beacon (influences emissary energy)
System.activateBeacon(432)  // Healing frequency
// Emissaries gain: +3 energy, +8 balance

System.activateBeacon(528)  // Love frequency
// Emissaries gain: +4 energy, +10 compassion
```

---

## Real-World Workflow

### Scenario: Track Asset Evaluation Over Time

```javascript
// 1. Initialize
const { engine, dashboard } = await SystemBootstrapV2.initialize();

// 2. Activate beacon to boost emissaries
System.activateBeacon(432);
console.log('✨ Healing frequency activated');

// 3. Wait 5 seconds for autonomy tick
await new Promise(resolve => setTimeout(resolve, 5000));

// 4. Check emissary states
const states = System.run('getAllEmissaryStates');
console.log('Average Energy:', 
  Object.values(states).reduce((sum, s) => sum + s.energy, 0) / 4
);

// 5. Now analyze asset (emissaries are energized)
const analysis = await System.analyzeAssetThroughEmissary('Kamata', 'ORA-001');
console.log('Verdict:', analysis.verdict);
console.log('Modification:', analysis.autonomyInfluence);

// 6. Compare with low-energy analysis
System.stopAutonomyLoop(); // Stop evolution
// Manually deplete energy
const kamata = System.emissary('Kamata');
System.memory.set('emissary_state_Kamata', {
  ...System.run('getEmissaryState', 'Kamata'),
  energy: 15
});

// 7. Analyze same asset with low energy
const lowEnergyAnalysis = await System.analyzeAssetThroughEmissary('Kamata', 'ORA-001');
console.log('Low Energy Verdict:', lowEnergyAnalysis.verdict);
console.log('Low Energy Modification:', lowEnergyAnalysis.autonomyInfluence);

// Result: Same asset gets different verdicts based on emissary state!
```

### Scenario: Multi-Emissary Consensus

```javascript
// Get all emissaries' perspectives on same asset
const asset = 'ORA-005';
const emissaryNames = ['Kamata', 'Amata', 'Ntala', 'Mandingus'];

const analyses = await Promise.all(
  emissaryNames.map(name => System.analyzeAssetThroughEmissary(name, asset))
);

console.log('Asset Analysis Summary:');
analyses.forEach(analysis => {
  console.log(`${analysis.emissary}`);
  console.log(`  Mood: ${analysis.emissaryMood}`);
  console.log(`  Energy: ${analysis.emissaryEnergy}`);
  console.log(`  Verdict: ${analysis.verdict}`);
  console.log(`  Influence: ${(analysis.autonomyInfluence * 100).toFixed(1)}%`);
});

// Consensus: Count verdicts
const verdictCounts = {};
analyses.forEach(a => {
  verdictCounts[a.verdict] = (verdictCounts[a.verdict] || 0) + 1;
});
console.log('Verdict Distribution:', verdictCounts);
```

---

## Understanding Autonomy Impact

### Energy State Effects

| Energy | Mood | Valuation Modifier | Decision Style |
|--------|------|-------------------|----------------|
| 90+ | Ascended | +15% | Aggressive, confident |
| 70-89 | Ascended | +12% | Optimistic |
| 50-69 | Balanced | 0% | Neutral |
| 25-49 | Diminished | -8% | Conservative |
| 0-24 | Critical | -15% | Defensive, pessimistic |

### Verdict Examples by Mood

**Kamata (Emotional):**
- Ascended + High Potential: **TRANSCENDENT HOLD**
- Balanced + Moderate: **WATCH**
- Critical + Any: **RETREAT**

**Amata (Security):**
- High Energy + Safe: **STRONGLY APPROVED**
- Low Energy + Any: **SUSPEND**
- Risky: **DENY**

**Ntala (Storage):**
- High Level + High Volume: **ARCHIVE_PRIME**
- Medium Volume: **STORE**
- Low Energy: **PRESERVE_ONLY**

**Mandingus (Control):**
- High Energy + Level 3+ + High Score: **DOMINATE**
- High Score: **EXECUTE**
- Low Energy: **DEFER**

---

## Configuration & Customization

### Change Autonomy Tick Rate

```javascript
const { engine } = await SystemBootstrapV2.initialize({
  tickRate: 2000  // 2 seconds instead of 5
});
```

### Manually Control Autonomy

```javascript
// Stop automatic ticking
System.stopAutonomyLoop();

// Restart with new rate
System.startAutonomyLoop(3000);

// Manual tick (immediate, no wait)
System.tickAllEmissaries();
```

### Access Raw Autonomy System

```javascript
// Direct access to autonomy engine
const autonomy = System.autonomy;

// Get modifier for asset evaluation
const modifier = autonomy.getEvaluationModifier('Kamata', assetData);

// Get influence on valuation
const influenced = autonomy.influenceValuation('Kamata', baseValuation);
```

---

## Troubleshooting

### "Emissary energy not changing"
```javascript
// Check if autonomy loop is running
console.log(System.autonomyTickInterval !== null ? 'Running' : 'Stopped');

// Check if beacons are active
console.log(System.beacons.isActive()); // true/false

// Manually trigger tick
System.tickAllEmissaries();
```

### "Verdicts are same regardless of energy"
```javascript
// Verify autonomy is influencing:
const state = System.run('getEmissaryState', 'Kamata');
console.log(state.energy); // Should change over time

// Check influence modifier:
const modifier = System.autonomy.getEvaluationModifier('Kamata', {});
console.log(modifier); // Should vary by energy/mood
```

### "Dashboard showing old data"
```javascript
// Dashboard pulls live from engine
Dashboard.getSnapshot(); // Always fresh

// Force refresh
System.tickAllEmissaries();
Dashboard.getSnapshot();
```

---

## Performance Notes

- **5-second tick rate**: Minimal overhead, ~2ms per tick
- **Memory usage**: ~5KB per emissary state
- **Beacon influence**: Real-time, instant energy adjustment
- **FlameMemory persistence**: Automatic after each tick

---

## Next Steps

1. ✅ Initialize with `SystemBootstrapV2.initialize()`
2. ✅ Monitor with `Dashboard.getSnapshot()`
3. ✅ Analyze with `System.analyzeAssetThroughEmissary()`
4. ✅ Observe evolution over time
5. 🔮 Integrate with ORA economy layer
6. 🔮 Build decision systems on emissary verdicts

---

**Emissaries are now autonomous, evolving entities within your system.**

🧠✨
