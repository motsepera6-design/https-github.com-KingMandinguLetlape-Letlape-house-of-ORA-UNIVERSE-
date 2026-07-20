import { v4 as uuid } from "uuid";
import { EventBus } from "../core/EventBus";
import { RecoveryRequest, RecoveryChannelKind } from "../types";
import { OFFICIAL_RECOVERY_CHANNELS, assertOfficialChannel } from "./RecoveryChannels";

/**
 * TARS — Tactical Asset Recovery Service.
 * NON-NEGOTIABLE LAW: only official recovery channels. Every request MUST
 * carry a legalBasis. Unauthorized recovery attempts are refused and logged.
 */
export class TARSService {
  private requests: RecoveryRequest[] = [];
  private refusals = 0;

  constructor(private readonly bus: EventBus) {}

  initiateRecovery(asset: string, channel: RecoveryChannelKind, legalBasis: string, requestedBy: string): RecoveryRequest {
    if (!legalBasis || legalBasis.trim().length < 10) {
      this.refusals += 1;
      console.error(`  [TARS REFUSAL #${this.refusals}] No valid legalBasis provided for ${asset}. Article IV stands. Request destroyed.`);
      throw new Error("TARS: legalBasis is required (min 10 chars). No law, no recovery.");
    }
    assertOfficialChannel(channel);

    const req: RecoveryRequest = {
      id: uuid(),
      asset,
      channel,
      legalBasis,
      requestedBy,
      requestedAt: Date.now(),
    };
    this.requests.push(req);
    const ch = OFFICIAL_RECOVERY_CHANNELS[channel];
    console.log(`  [TARS] Recovery opened: ${asset}`);
    console.log(`      Channel: ${channel} -> ${ch.authority}`);
    console.log(`      Process: ${ch.process}`);
    console.log(`      Legal basis filed: "${legalBasis}"`);
    this.bus.emit("tars:recovery", req.id);
    return req;
  }

  refusalCount(): number {
    return this.refusals;
  }

  openRecoveries(): RecoveryRequest[] {
    return [...this.requests];
  }
}
