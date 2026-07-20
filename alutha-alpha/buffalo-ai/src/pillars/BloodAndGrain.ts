import { v4 as uuid } from "uuid";
import { BasePillar } from "./BasePillar";
import { HerdBus } from "../core/HerdBus";
import { ResourceFlow } from "../types";

/**
 * Blood & Grain — Resource Flow pillar.
 * Healthy circulation of OTZA, attention, and operational energy.
 * Blood that pools, rots. Grain that moves, feeds.
 */
export class BloodAndGrain extends BasePillar {
  private flows: ResourceFlow[] = [];

  constructor(bus: HerdBus) {
    super("BLOOD_AND_GRAIN", "Blood & Grain", bus);
  }

  allocate(resource: string, from: string, to: string, amount: number): ResourceFlow {
    const flow: ResourceFlow = {
      id: uuid(),
      resource, from, to, amount,
      rhythm: amount > 0 ? "HEALTHY" : "BLOCKED",
      at: Date.now(),
    };
    this.flows.push(flow);
    this.log(`${amount} ${resource} flows ${from} → ${to} [${flow.rhythm}]. The body is fed.`);
    this.bus.emit("resource:flow", flow);
    return flow;
  }

  circulationCount(): number { return this.flows.length; }
}
