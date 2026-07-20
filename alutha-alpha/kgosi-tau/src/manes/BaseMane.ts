import { v4 as uuid } from "uuid";
import { ThroneBus } from "../core/ThroneBus";

/** BaseMane — one of the five manes. Authority without aggression. */
export abstract class BaseMane {
  readonly id: string = uuid();

  constructor(
    public readonly mane: string,
    public readonly title: string,
    protected readonly bus: ThroneBus
  ) {}

  boot(): void {
    console.log(`  [MANE] ${this.title} ... BURNING.`);
  }

  protected log(msg: string): void {
    console.log(`  [${this.mane}] ${msg}`);
  }
}
