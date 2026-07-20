import { BaseAgent } from "./BaseAgent";

/**
 * Resego Messenger — the call that travels the land.
 * When one horn sounds, the whole territory hears.
 */
export class ResegoMessenger extends BaseAgent {
  private callsSent = 0;

  constructor(bus: ConstructorParameters<typeof BaseAgent>[2]) {
    super("Resego Messenger", "The Call That Travels the Land", bus);
  }

  protected sense(): void {
    // Listens to the horizon for calls that need carrying.
  }

  broadcast(message: string): void {
    this.callsSent += 1;
    console.log(`  [CALL #${this.callsSent}] Resego sends word across the land: "${message}"`);
  }
}
