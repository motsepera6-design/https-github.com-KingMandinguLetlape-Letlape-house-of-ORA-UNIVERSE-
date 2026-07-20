# 🧠 EMISSARY AUTONOMY SYSTEM - DOCUMENTATION

## Overview

The Emissary Autonomy System transforms Kamara Temple OS emissaries from static agents into dynamic, evolving entities that maintain their own internal state and respond autonomously to system events.

---

## 🔄 Core Autonomy Loop

Each emissary undergoes an autonomous tick cycle every 5 seconds (configurable):

```
┌─────────────────────────────────────┐
│    AUTONOMY TICK CYCLE (5 sec)      │
├─────────────────────────────────────┤
│ 1. Energy Decay (-1)                │
│ 2. Beacon Influence Check           │
│ 3. Experience Accumulation (+2)     │
│ 4. Mood Recalculation               │
│ 5. Level-Up Check (100 exp → +1)    │
│ 6. Event Reaction Handling          │
│ 7. State Persistence (FlameMemory)  │
└─────────────────────────────────────┘
```

---

## ⚡ Energy System

### Range: 0-100

**Energy States:**
- **Ascended** (75-100): Peak capability, +15% judgment confidence
- **Balanced** (50-75): Normal operation
- **Diminished** (25-50): Reduced capability
- **Critical** (0-25): Emergency mode, -15% judgment confidence

**Energy Sources:**
- **Passive Decay**: -1 per tick
- **Beacon Frequency**:
  - 108Hz (Divine): +2
  - 432Hz (Healing): +3
  - 528Hz (Love): +4
  - 741Hz (Crown): +2
- **Event Reactions**:
  - Asset Analyzed: +2
  - Inquiry Received: -1
  - Sigil Activated: +5
  - Beacon Activated: +3
- **Level Up**: +15 (when experiencing reaches 100)

---

## 😊 Mood System

Mood is automatically calculated from energy and affects asset evaluation verdicts:

```javascript
if (energy > 75) mood = 'ascended'      // Optimistic bias
else if (energy > 50) mood = 'balanced' // Neutral
else if (energy > 25) mood = 'diminished' // Cautious
else mood = 'critical'                  // Pessimistic bias
```

### Mood Effects on Verdicts:
- **Ascended**: More positive evaluations, higher confidence
- **Balanced**: Standard evaluation logic
- **Diminished**: More conservative verdicts
- **Critical**: Defensive, risk-averse decisions

---

## 📈 Experience & Leveling

**Experience Mechanics:**
- Base Experience: +2 per tick
- Level Up Threshold: 100 experience points
- Reset: Experience resets to 0 at level up
- Persistent Tracking: Total Experience tracked separately

**Level Benefits:**
- Level 1: Base capability
- Level 2-3: Improved decision precision
- Level 4+: Advanced abilities (emissary-specific)

---

## 🎯 Emissary-Specific Behaviors

### Kamata (Emotional Intelligence)
- **Resonance**: ETHEREAL
- **Base Empathy**: 90
- **Energy Effect**: Mood heavily influences intuitive judgments
- **Behavior**: Becomes increasingly optimistic/pessimistic with energy
- **Special**: Can achieve "TRANSCENDENT HOLD" verdict when ascended

### Amata (Security & Boundaries)
- **Resonance**: PROTECTIVE
- **Base Caution**: 95
- **Energy Effect**: Controls threat perception and defensiveness
- **Behavior**: More vigilant when energized, suspicious when depleted
- **Special**: Can suspend evaluations when critical

### Ntala (Storage & Memory)
- **Resonance**: VAULT
- **Base Organization**: 98
- **Energy Effect**: Determines storage capacity and clarity
- **Behavior**: Expands vault when energized, preserves essential when depleted
- **Loves**: 108Hz frequency (Divine)
- **Special**: ARCHIVE_PRIME verdict at high level + high volume

### Mandingus (Control & Governance)
- **Resonance**: SOVEREIGN
- **Base Authority**: 95
- **Energy Effect**: Determines execution power and dominion
- **Behavior**: More commanding when energized
- **Special**: DOMINATE verdict when high level + high energy + high score

---

## 🔮 Asset Valuation Influence

When analyzing assets, emissary autonomy modifies valuations:

```javascript
modifier = baseModifier
  × moodBias()        // ±15% based on mood
  × confidenceFactor() // 0.8 to 1.2 based on energy
  × experienceFactor() // 1.0 to 1.3 based on total experience

modifiedScore = baseScore × modifier
```

### Example Scenario:
```
Kamata analyzing ORA-001:
- Current Energy: 82 (ascended)
- Current Mood: ascended
- Total Experience: 250
- Base Score: 70

Modifier Calculation:
  Mood Bias: 1.15 (ascended +15%)
  Confidence: 1.12 (82 energy → 80% + 40% of 0.4)
  Experience: 1.075 (cap at 1.3)
  Total: 1.15 × 1.12 × 1.075 = 1.39

Modified Score: 70 × 1.39 = 97
Verdict: "TRANSCENDENT HOLD" (ascended + potential > 60)
```

---

## 🎪 Event System

The autonomy system responds to system-wide events:

### Event Types:

**ASSET_ANALYZED**
- Triggered when emissary evaluates asset
- Energy: +2
- Increases analysis count

**INQUIRY_RECEIVED**
- Triggered when buyer submits offer
- Energy: -1 (mental effort)
- Increases inquiry count

**BEACON_ACTIVATED**
- Triggered when system activates frequency beacon
- Energy: +3 immediately
- Emissary receives specific frequency boost

**SIGIL_ACTIVATED**
- Triggered when symbolic sigil is activated
- Energy: +5
- Sigil added to active list

---

## 📊 Monitoring & Metrics

### Dashboard Access:

```javascript
// Get real-time snapshot
Dashboard.getSnapshot()
// Returns: timestamp, system status, emissary states, beacons, memory

// Get system metrics
Dashboard.getMetrics()
// Returns: system energy, level, experience, mood distribution, evolution rate

// Print ASCII dashboard
SystemBootstrapV2.printDashboard(Dashboard)
// Prints formatted console output
```

### Individual Emissary State:

```javascript
System.run('getEmissaryState', 'Kamata')
// Returns: {
//   name: 'Kamata',
//   energy: 75,
//   mood: 'ascended',
//   level: 3,
//   experience: 45,
//   totalExp: 245,
//   actionCount: 50,
//   lastDecision: 'AMPLIFY_INTUITION'
// }
```

---

## 🎮 Usage Examples

### Initialize with Autonomy:
```javascript
import { SystemBootstrapV2 } from './system/bootstrapV2.js';

const { engine, bridge, dashboard } = await SystemBootstrapV2.initialize();
// Autonomy loop starts automatically
```

### Get Emissary with Autonomy Data:
```javascript
const kamata = System.emissary('Kamata');
console.log(kamata.energy);        // 75
console.log(kamata.mood);          // "ascended"
console.log(kamata.level);         // 2
```

### Analyze with Autonomy Influence:
```javascript
const analysis = await System.analyzeAssetThroughEmissary('Kamata', 'ORA-001');
console.log(analysis.emissaryEnergy);        // 75
console.log(analysis.influencedValuation);   // Modified score shown
console.log(analysis.autonomyInfluence);     // 1.39 modifier
```

### Manually Tick (advanced):
```javascript
// Force manual tick instead of waiting for interval
System.tickAllEmissaries({ type: 'ASSET_ANALYZED', data: {...} });
```

### Control Autonomy Loop:
```javascript
// Stop automatic ticking
System.stopAutonomyLoop();

// Resume
System.startAutonomyLoop(5000); // 5 second interval
```

---

## 🔐 State Persistence

All emissary states are stored in FlameMemory:

```javascript
// Retrieve persisted state
const savedState = System.memory.get('emissary_state_Kamata');

// All changes automatically persisted after each tick
```

---

## 🚀 Advanced Configurations

### Custom Tick Rate:
```javascript
const { engine } = await SystemBootstrapV2.initialize({
  tickRate: 2000 // 2 second ticks instead of 5
});
```

### Custom Energy Decay:
// Modify in EmissaryAutonomy.tickEmissary() energy decay calculation

### Custom Mood Thresholds:
// Modify in EmissaryAutonomy.updateMood() energy brackets

---

## 📋 State Structure

```javascript
{
  name: string,           // 'Kamata', 'Amata', etc
  energy: number,         // 0-100
  mood: string,           // 'ascended', 'balanced', 'diminished', 'critical'
  level: number,          // 1+
  experience: number,     // 0-99 (resets at 100)
  totalExp: number,       // Lifetime experience
  lastAction: string,     // Last action taken
  createdAt: timestamp,   // When state was created
  actionCount: number,    // Total actions performed
  resonanceFrequency: number, // Currently active frequency
  activeSigils: string[], // Active sigil names
  behavioral: object      // Emissary-specific traits
}
```

---

## ✨ System Integration

Autonomy system is fully integrated with:
- **FlameMemory**: All states persisted
- **SoulBeacons**: Frequency influence on energy
- **ORA System**: Asset valuation modification
- **Bridge Layer**: Event propagation

---

## 🌟 Future Enhancements

- [ ] Emissary conflict resolution (competing verdicts)
- [ ] Learning from past decisions
- [ ] Multi-sigil combination effects
- [ ] Personality drift over time
- [ ] Emissary communication/consensus
- [ ] Emotional contagion between emissaries

---

**Status**: ✅ **FULLY OPERATIONAL**

Emissaries are now living, breathing entities within Kamara Temple OS.
