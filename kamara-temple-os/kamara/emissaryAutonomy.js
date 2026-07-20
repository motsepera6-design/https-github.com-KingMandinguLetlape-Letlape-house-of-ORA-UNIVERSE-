/**
 * EMISSARY AUTONOMY SYSTEM
 * Autonomous behavioral evolution for symbolic AI agents
 * 
 * Each emissary maintains:
 * - Internal energy state (0-100)
 * - Mood/temperament (critical, diminished, balanced, ascended)
 * - Experience & evolution level
 * - Behavioral influence over asset evaluations
 * - Autonomic reactions to system events
 */

class EmissaryAutonomy {
  constructor(flameMemory, soulBeacons, sigilMap) {
    this.memory = flameMemory;
    this.beacons = soulBeacons;
    this.sigils = sigilMap;
    this.autonomousStates = new Map();
    this.eventLog = [];
  }

  /**
   * Initialize or retrieve emissary state
   */
  initializeState(emissaryName) {
    if (this.autonomousStates.has(emissaryName)) {
      return this.autonomousStates.get(emissaryName);
    }

    const state = {
      name: emissaryName,
      energy: 50,
      mood: 'neutral',
      level: 1,
      experience: 0,
      totalExp: 0,
      lastAction: 'init',
      createdAt: Date.now(),
      actionCount: 0,
      resonanceFrequency: null,
      activeSigils: [],
      behavioral: this.getEmissaryDefaults(emissaryName),
    };

    this.autonomousStates.set(emissaryName, state);
    this.memory.set(`emissary_state_${emissaryName}`, state);
    return state;
  }

  /**
   * Get default behavioral modifiers for emissary
   */
  getEmissaryDefaults(name) {
    const defaults = {
      Kamata: { empathy: 90, intuition: 85, resonance: 'ETHEREAL' },
      Amata: { caution: 95, defensiveness: 0.9, resonance: 'PROTECTIVE' },
      Ntala: { organization: 98, precision: 92, resonance: 'VAULT' },
      Mandingus: { authority: 95, execution: 88, resonance: 'SOVEREIGN' },
    };
    return defaults[name] || {};
  }

  /**
   * Autonomous tick - called periodically
   */
  tickEmissary(name, eventContext = {}) {
    const state = this.initializeState(name);

    // Passive energy decay
    state.energy = Math.max(0, state.energy - 1);

    // Check beacons
    const activeFreq = this.beacons.activeFrequency;
    if (activeFreq) {
      state.resonanceFrequency = activeFreq;
      this.applyBeaconInfluence(state, activeFreq);
    }

    // Experience accumulation
    state.experience += 2;
    state.totalExp += 2;
    state.actionCount += 1;

    // Update mood
    this.updateMood(state);

    // Level up check
    if (state.experience >= 100) {
      state.level += 1;
      state.experience = 0;
      state.energy = Math.min(100, state.energy + 15);
    }

    // Apply event reactions
    if (eventContext.type) {
      this.handleEvent(state, eventContext);
    }

    // Clamp energy
    state.energy = Math.max(0, Math.min(100, state.energy));

    // Persist state
    this.autonomousStates.set(name, state);
    this.memory.set(`emissary_state_${name}`, state);

    return state;
  }

  /**
   * Apply beacon frequency influence
   */
  applyBeaconInfluence(state, frequency) {
    switch (frequency) {
      case 108: // Divine
        state.energy += 2;
        break;
      case 432: // Healing
        state.energy += 3;
        break;
      case 528: // Love
        state.energy += 4;
        break;
      case 741: // Crown
        state.energy += 2;
        break;
    }
  }

  /**
   * Handle system events
   */
  handleEvent(state, eventContext) {
    const { type, data } = eventContext;
    switch (type) {
      case 'ASSET_ANALYZED':
        state.energy += 2;
        break;
      case 'INQUIRY_RECEIVED':
        state.energy -= 1;
        break;
      case 'SIGIL_ACTIVATED':
        state.energy += 5;
        break;
      case 'BEACON_ACTIVATED':
        state.energy += 3;
        break;
    }
  }

  /**
   * Update mood based on energy
   */
  updateMood(state) {
    if (state.energy > 75) {
      state.mood = 'ascended';
    } else if (state.energy > 50) {
      state.mood = 'balanced';
    } else if (state.energy > 25) {
      state.mood = 'diminished';
    } else {
      state.mood = 'critical';
    }
  }

  /**
   * Tick all emissaries
   */
  tickAllEmissaries(eventContext = {}) {
    const emissaryNames = ['Kamata', 'Amata', 'Ntala', 'Mandingus'];
    return emissaryNames.map((name) => this.tickEmissary(name, eventContext));
  }

  /**
   * Get emissary state
   */
  getState(name) {
    return this.autonomousStates.get(name) || this.initializeState(name);
  }

  /**
   * Get all emissary states
   */
  getAllStates() {
    return {
      Kamata: this.getState('Kamata'),
      Amata: this.getState('Amata'),
      Ntala: this.getState('Ntala'),
      Mandingus: this.getState('Mandingus'),
    };
  }

  /**
   * Get emissary influence modifier for ORA evaluation
   */
  getEvaluationModifier(emissaryName, assetData) {
    const state = this.autonomousStates.get(emissaryName);
    if (!state) return 1.0;

    let modifier = 1.0;

    // Mood affects judgment
    if (state.mood === 'ascended') modifier *= 1.15;
    else if (state.mood === 'critical') modifier *= 0.85;

    // Energy affects confidence
    modifier *= 0.8 + (state.energy / 100) * 0.4;

    // Experience affects precision
    const expBoost = 1.0 + (state.totalExp / 1000) * 0.2;
    modifier *= Math.min(1.3, expBoost);

    return modifier;
  }

  /**
   * Influence asset valuation based on emissary state
   */
  influenceValuation(emissaryName, baseValuation) {
    const modifier = this.getEvaluationModifier(emissaryName, {});
    return {
      baseScore: baseValuation.score,
      modifiedScore: Math.round(baseValuation.score * modifier),
      modifier: modifier,
      emissaryMood: this.getState(emissaryName).mood,
    };
  }
}

export { EmissaryAutonomy };
