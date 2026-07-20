/**
 * ENHANCED KAMARA ENGINE V2 - With Emissary Autonomy
 * Integrates autonomous behavioral system into core runtime
 */

import { EmissaryAutonomy } from './kamara/emissaryAutonomy.js';

class KamaraEngineV2 {
  constructor() {
    this.emissaries = {};
    this.memory = null;
    this.registry = {};
    this.beacons = null;
    this.anchors = null;
    this.oraSystem = null;
    this.autonomy = null;
    this.initialized = false;
    this.autonomyTickInterval = null;
    this.tickRate = 5000; // 5 seconds
  }

  /**
   * Initialize all system components with autonomy
   */
  async init(config = {}) {
    console.log('🟣 Kamara Temple OS V2: Initializing With Autonomy...');
    
    const { FlameMemory } = await import('./kamara/flameMemory.js');
    const { SoulBeacons } = await import('./kamara/soulBeacons.js');
    const { DimensionalAnchors } = await import('./kamara/dimensionalAnchors.js');
    const { loadEmissaries } = await import('./kamara/emissaries.js');
    const { loadSigilMap } = await import('./kamara/sigilMap.js');
    const { KazamLogic } = await import('./kamara/kazamLogic.js');
    const { EmissaryAutonomy } = await import('./kamara/emissaryAutonomy.js');
    const { ORASystem } = await import('./ora/oraSystem.js');
    
    this.memory = new FlameMemory();
    this.beacons = new SoulBeacons();
    this.anchors = new DimensionalAnchors();
    this.kazam = new KazamLogic();
    this.oraSystem = new ORASystem();
    this.emissaries = await loadEmissaries();
    this.sigilMap = await loadSigilMap();
    
    this.autonomy = new EmissaryAutonomy(this.memory, this.beacons, this.sigilMap);
    console.log('✨ Emissary Autonomy System: ONLINE');
    
    Object.keys(this.emissaries).forEach(name => {
      this.autonomy.initializeState(name);
    });
    
    this.registerCoreCommands();
    this.startAutonomyLoop(config.tickRate || this.tickRate);
    
    this.initialized = true;
    console.log('🌟 System Initialized: Kamara Temple OS V2 Online');
    
    return this;
  }

  /**
   * Register core system commands
   */
  registerCoreCommands() {
    this.registry['quickAdd'] = (a, b) => a + b;
    this.registry['getStatus'] = () => this.getStatus();
    this.registry['listEmissaries'] = () => Object.keys(this.emissaries);
    this.registry['getMemory'] = (key) => this.memory.get(key);
    this.registry['setMemory'] = (key, value) => this.memory.set(key, value);
    this.registry['getEmissaryState'] = (name) => this.autonomy.getState(name);
    this.registry['getAllEmissaryStates'] = () => this.autonomy.getAllStates();
    this.registry['tickAllEmissaries'] = () => this.autonomy.tickAllEmissaries();
  }

  /**
   * Start autonomy loop
   */
  startAutonomyLoop(interval) {
    if (this.autonomyTickInterval) clearInterval(this.autonomyTickInterval);
    console.log(`⏰ Starting autonomy loop: tick every ${interval}ms`);
    
    this.autonomyTickInterval = setInterval(() => {
      this.tickAllEmissaries();
    }, interval);
  }

  /**
   * Stop autonomy loop
   */
  stopAutonomyLoop() {
    if (this.autonomyTickInterval) {
      clearInterval(this.autonomyTickInterval);
      this.autonomyTickInterval = null;
      console.log('⏹️  Autonomy loop stopped');
    }
  }

  /**
   * Execute a registered command
   */
  run(commandName, ...args) {
    if (!this.initialized) throw new Error('System not initialized');
    if (!this.registry[commandName]) throw new Error(`Command not found: ${commandName}`);
    return this.registry[commandName](...args);
  }

  /**
   * Get emissary by name with autonomy state
   */
  emissary(name) {
    if (!this.emissaries[name]) throw new Error(`Emissary not found: ${name}`);
    const base = { ...this.emissaries[name] };
    const autonomyState = this.autonomy.getState(name);
    return {
      ...base,
      autonomousState: autonomyState,
      currentMood: autonomyState.mood,
      energy: autonomyState.energy,
      level: autonomyState.level,
    };
  }

  /**
   * Get system status with autonomy data
   */
  getStatus() {
    const states = this.autonomy.getAllStates();
    const avgEnergy = Object.values(states).reduce((sum, s) => sum + s.energy, 0) / Object.keys(states).length;
    
    return {
      initialized: this.initialized,
      emissaries: Object.keys(this.emissaries),
      autonomyActive: !!this.autonomyTickInterval,
      memorySize: this.memory.size(),
      beaconActive: this.beacons.isActive(),
      averageEmissaryEnergy: Math.round(avgEnergy),
      emissaryStates: states,
      oraAssetsCount: this.oraSystem.assetCount(),
    };
  }

  /**
   * Tick all emissaries manually
   */
  tickAllEmissaries(eventContext = {}) {
    return this.autonomy.tickAllEmissaries(eventContext);
  }

  /**
   * Trigger event on emissary system
   */
  triggerEvent(eventType, data = {}) {
    const context = { type: eventType, data };
    const results = this.autonomy.tickAllEmissaries(context);
    console.log(`🔔 Event triggered: ${eventType}`);
    return results;
  }

  /**
   * Activate beacon and notify emissaries
   */
  activateBeacon(frequency = 432) {
    const result = this.beacons.activate(frequency);
    this.triggerEvent('BEACON_ACTIVATED', { frequency });
    return result;
  }

  /**
   * Analyze asset with autonomous emissary state influence
   */
  async analyzeAssetThroughEmissary(emissaryName, assetId) {
    const emissaryData = this.emissary(emissaryName);
    const autonomousState = this.autonomy.getState(emissaryName);
    const assetData = this.oraSystem.getAsset(assetId);
    
    if (!assetData) throw new Error(`Asset not found: ${assetId}`);
    
    const baseValuation = this.oraSystem.getValuation(assetId);
    const influencedValuation = this.autonomy.influenceValuation(emissaryName, baseValuation);
    
    this.triggerEvent('ASSET_ANALYZED', { assetId, emissary: emissaryName });
    
    const verdict = this.evaluateAsset(emissaryData, assetData, influencedValuation, autonomousState);
    
    return {
      emissary: emissaryData.name,
      emissaryRole: emissaryData.role,
      emissaryMood: autonomousState.mood,
      emissaryEnergy: autonomousState.energy,
      emissaryLevel: autonomousState.level,
      asset: assetData,
      baseValuation,
      influencedValuation,
      verdict,
      autonomyInfluence: influencedValuation.modifier,
      timestamp: new Date().toISOString(),
    };
  }

  /**
   * Evaluate asset with autonomy influence
   */
  evaluateAsset(emissary, asset, valuation, autonomousState) {
    const score = valuation.modifiedScore || valuation.score || 0;
    const potential = valuation.potentialIndex || 0;
    const energy = autonomousState.energy;
    const mood = autonomousState.mood;
    
    let verdict = 'NEUTRAL';
    
    if (emissary.name === 'Kamata') {
      if (mood === 'ascended' && potential > 60) verdict = 'TRANSCENDENT HOLD';
      else if (potential > 75) verdict = 'STRONG HOLD';
      else if (potential > 50) verdict = 'WATCH';
      else if (mood === 'critical') verdict = 'RETREAT';
      else verdict = 'LOW PRIORITY';
    } else if (emissary.name === 'Amata') {
      if (energy > 80 && valuation.securityScore > 80) verdict = 'STRONGLY APPROVED';
      else if (valuation.securityScore > 80) verdict = 'APPROVED';
      else if (valuation.securityScore > 50) verdict = 'REVIEW';
      else if (energy < 30) verdict = 'SUSPEND';
      else verdict = 'DENY';
    } else if (emissary.name === 'Ntala') {
      if (autonomousState.level > 3 && asset.volume > 1000) verdict = 'ARCHIVE_PRIME';
      else if (asset.volume > 1000) verdict = 'ARCHIVE';
      else if (asset.volume > 500) verdict = 'STORE';
      else if (energy < 20) verdict = 'PRESERVE_ONLY';
      else verdict = 'CACHE';
    } else if (emissary.name === 'Mandingus') {
      if (energy > 80 && autonomousState.level > 2 && score > 70) verdict = 'DOMINATE';
      else if (score > 80) verdict = 'EXECUTE';
      else if (score > 50) verdict = 'QUEUE';
      else if (energy < 30) verdict = 'DEFER';
      else verdict = 'PENDING';
    }
    
    return verdict;
  }

  /**
   * Create inquiry with event trigger
   */
  createInquiry(assetId, buyerData) {
    const inquiry = this.oraSystem.createInquiry(assetId, buyerData);
    this.triggerEvent('INQUIRY_RECEIVED', { assetId, buyerName: buyerData.name });
    return inquiry;
  }

  /**
   * Activate sigil and trigger event
   */
  activateSigil(sigilName) {
    const activeSigils = this.memory.get('active_sigils') || [];
    if (!activeSigils.includes(sigilName)) {
      activeSigils.push(sigilName);
      this.memory.set('active_sigils', activeSigils);
    }
    this.triggerEvent('SIGIL_ACTIVATED', { sigil: sigilName });
    return { activated: true, sigil: sigilName };
  }
}

export { KamaraEngineV2 };
