import { v4 as uuid } from "uuid";
import { HerdBus } from "../core/HerdBus";
import { PillarName } from "../types";

/**
 * BasePillar — one of the six legs the herd walks on.
 */
export abstract class BasePillar {
  readonly id: string = uuid();

  constructor(
    public readonly pillar: PillarName,
    public readonly title: string,
    protected readonly bus: HerdBus
  ) {}

  boot(): void {
    console.log(`  [PILLAR] ${this.title} (${this.pillar}) ... STANDING. The herd feels the ground.`);
  }

  protected log(msg: string): void {
    console.log(`  [${this.pillar}] ${msg}`);
  }
}
