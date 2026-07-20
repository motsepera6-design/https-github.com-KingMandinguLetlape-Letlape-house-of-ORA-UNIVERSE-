import { v4 as uuid } from "uuid";
import { MemoryBus } from "../core/MemoryBus";

/** BaseTusk — one of the six tusks. Moves slowly, carries much. */
export abstract class BaseTusk {
  readonly id: string = uuid();

  constructor(
    public readonly tusk: string,
    public readonly title: string,
    protected readonly bus: MemoryBus
  ) {}

  boot(): void {
    console.log(`  [TUSK] ${this.title} ... CARRYING.`);
  }

  protected log(msg: string): void {
    console.log(`  [${this.tusk}] ${msg}`);
  }
}
