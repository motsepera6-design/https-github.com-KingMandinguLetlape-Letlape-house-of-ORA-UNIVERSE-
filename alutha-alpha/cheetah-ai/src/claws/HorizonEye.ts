import { v4 as uuid } from "uuid";
import { BaseClaw } from "./BaseClaw";
import { RunBus } from "../core/RunBus";
import { Sighting, SightingKind, Weight } from "../types";
import { cheetahConfig } from "../config/cheetah.config";

/**
 * Horizon Eye — Long Sight.
 * Long-range scanning. Early opportunity & threat detection.
 */
export class HorizonEye extends BaseClaw {
  private watchedZones = new Set<string>();

  constructor(bus: RunBus) {
    super("HORIZON_EYE", "Horizon Eye — Long Sight", bus);
  }

  watch(zone: string): void {
    if (this.watchedZones.size >= cheetahConfig.maxZonesWatched) {
      const first = this.watchedZones.values().next().value;
      if (first) this.watchedZones.delete(first);
    }
    this.watchedZones.add(zone);
  }

  scan(zone: string, kind: SightingKind, description: string, opts: Partial<Sighting> = {}): Sighting {
    const sighting: Sighting = {
      id: uuid(),
      zone,
      kind,
      description,
      weight: (opts.weight ?? "LIGHT") as Weight,
      reversible: opts.reversible ?? true,
      sustained: opts.sustained ?? false,
      estimatedCostMs: opts.estimatedCostMs ?? 500,
      value: opts.value ?? 50,
      spottedAt: Date.now(),
    };
    this.log(`Sighting in ${zone}: ${description} [${kind}/${sighting.weight}/v${sighting.value}]`);
    this.bus.emit("sighting:made", sighting);
    return sighting;
  }

  zonesWatched(): number { return this.watchedZones.size; }
}
