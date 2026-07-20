/**
 * ENHANCED BOOTSTRAP V2 - With Autonomy System
 * Loads and starts Kamara Temple OS V2 + Autonomy + ORA Bridge
 */

import { KamaraEngineV2 } from '../core/engineV2.js';
import { BridgeSystem } from '../core/bridge.js';
import { AutonomyDashboard } from '../system/autonomyDashboard.js';

class SystemBootstrapV2 {
  static async initialize(config = {}) {
    console.log('🟣 KAMARA TEMPLE OS V2 - INITIALIZATION SEQUENCE');
    console.log('════════════════════════════════════════════════════════════');
    
    // Create engine with autonomy
    const engine = new KamaraEngineV2();
    await engine.init(config);
    
    // Create bridge
    const bridge = new BridgeSystem(engine);
    
    // Create dashboard
    const dashboard = new AutonomyDashboard(engine);
    
    // Expose to global scope
    if (typeof window !== 'undefined') {
      window.System = engine;
      window.Bridge = bridge;
      window.Dashboard = dashboard;
      window.KamaraEngineV2 = KamaraEngineV2;
    }
    
    console.log('✨ Autonomy System: INITIALIZED');
    console.log('🔔 Event System: READY');
    console.log('📊 Dashboard: ACTIVE');
    console.log('\n🌟 System Ready');
    console.log('Available: window.System, window.Bridge, window.Dashboard');
    
    return { engine, bridge, dashboard };
  }

  /**
   * Print autonomy dashboard
   */
  static printDashboard(dashboard) {
    console.clear();
    console.log(dashboard.toASCII());
  }
}

export { SystemBootstrapV2 };
