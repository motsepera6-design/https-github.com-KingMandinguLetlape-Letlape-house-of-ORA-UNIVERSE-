/**
 * AUTONOMY DASHBOARD
 * Real-time monitoring of emissary autonomous behaviors
 */

class AutonomyDashboard {
  constructor(engine) {
    this.engine = engine;
    this.refreshRate = 1000;
  }

  /**
   * Get real-time system snapshot
   */
  getSnapshot() {
    const states = this.engine.autonomy.getAllStates();
    
    return {
      timestamp: new Date().toISOString(),
      systemStatus: this.engine.getStatus(),
      emissaries: {
        Kamata: this.formatEmissarySnapshot(states.Kamata),
        Amata: this.formatEmissarySnapshot(states.Amata),
        Ntala: this.formatEmissarySnapshot(states.Ntala),
        Mandingus: this.formatEmissarySnapshot(states.Mandingus),
      },
      beacons: {
        active: this.engine.beacons.isActive(),
        frequency: this.engine.beacons.activeFrequency,
        log: this.engine.beacons.getLog().slice(-5),
      },
      memory: {
        size: this.engine.memory.size(),
        recentActions: this.engine.memory.getHistory(5),
      },
    };
  }

  /**
   * Format emissary snapshot
   */
  formatEmissarySnapshot(state) {
    return {
      name: state.name,
      energy: state.energy,
      mood: state.mood,
      level: state.level,
      experience: state.experience,
      totalExp: state.totalExp,
      actionCount: state.actionCount,
      activeSigils: state.activeSigils,
      resonance: state.resonanceFrequency,
      uptime: Math.floor((Date.now() - state.createdAt) / 1000),
    };
  }

  /**
   * Get autonomy metrics
   */
  getMetrics() {
    const states = this.engine.autonomy.getAllStates();
    const values = Object.values(states);

    const avgEnergy = values.reduce((sum, s) => sum + s.energy, 0) / values.length;
    const avgLevel = values.reduce((sum, s) => sum + s.level, 0) / values.length;
    const avgExp = values.reduce((sum, s) => sum + s.totalExp, 0) / values.length;

    return {
      systemEnergy: Math.round(avgEnergy),
      systemLevel: avgLevel.toFixed(1),
      systemExperience: Math.round(avgExp),
      emissaryCount: values.length,
      moodDistribution: this.getMoodDistribution(states),
      evolutionRate: this.calculateEvolutionRate(states),
    };
  }

  /**
   * Get mood distribution
   */
  getMoodDistribution(states) {
    const moodCounts = {};
    Object.values(states).forEach((state) => {
      moodCounts[state.mood] = (moodCounts[state.mood] || 0) + 1;
    });
    return moodCounts;
  }

  /**
   * Calculate evolution rate
   */
  calculateEvolutionRate(states) {
    const totalActions = Object.values(states).reduce((sum, s) => sum + s.actionCount, 0);
    const uptime = Math.min(...Object.values(states).map(s => (Date.now() - s.createdAt) / 1000)) || 1;
    return (totalActions / uptime).toFixed(2);
  }

  /**
   * Format dashboard as ASCII
   */
  toASCII() {
    const snap = this.getSnapshot();
    const metrics = this.getMetrics();

    let output = '\n';
    output += '╔════════════════════════════════════════════════════════════╗\n';
    output += '║       🧠 KAMARA AUTONOMY DASHBOARD - REAL-TIME MONITOR    ║\n';
    output += '╚════════════════════════════════════════════════════════════╝\n';
    output += `\n⏰ Timestamp: ${snap.timestamp}\n`;

    output += '\n📊 SYSTEM METRICS\n';
    output += `  Energy: ${metrics.systemEnergy}/100\n`;
    output += `  Evolution Level: ${metrics.systemLevel}\n`;
    output += `  Experience: ${metrics.systemExperience}\n`;

    output += '\n🌟 EMISSARY STATUS\n';
    Object.values(snap.emissaries).forEach((e) => {
      output += `\n  ${e.name}\n`;
      output += `    Energy: ${this.energyBar(e.energy)} ${e.energy}/100\n`;
      output += `    Mood: ${e.mood.toUpperCase()}\n`;
      output += `    Level: ${e.level} | Exp: ${e.experience}\n`;
    });

    output += '\n🔔 BEACON\n';
    output += `  Status: ${snap.beacons.active ? 'ACTIVE' : 'INACTIVE'}\n`;
    if (snap.beacons.active) {
      output += `  Frequency: ${snap.beacons.frequency}Hz\n`;
    }

    return output;
  }

  /**
   * Create energy bar visualization
   */
  energyBar(energy) {
    const filled = Math.round(energy / 10);
    const empty = 10 - filled;
    return '█'.repeat(filled) + '░'.repeat(empty);
  }
}

export { AutonomyDashboard };
