import { v4 as uuid } from "uuid";
import { RunBus } from "../core/RunBus";

/** BaseClaw — one of the five claws. Speaks little, acts fast. */
export abstract class BaseClaw {
  readonly id: string = uuid();

  constructor(
    public readonly claw: string,
    public readonly title: string,
    protected readonly bus: RunBus
  ) {}

  boot(): void {
    console.log(`  [CLAW] ${this.title} ... READY.`);
  }

  protected log(msg: string): void {
    console.log(`  [${this.claw}] ${msg}`);
  }
}
