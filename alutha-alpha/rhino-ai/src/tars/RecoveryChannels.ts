import { RecoveryChannelKind } from "../types";

/**
 * TARS Recovery Channels — OFFICIAL AND LEGAL ONLY.
 * The Rhino does not break fences to recover what is his.
 * He walks through the gates the law built.
 */
export const OFFICIAL_RECOVERY_CHANNELS: Record<RecoveryChannelKind, { authority: string; process: string }> = {
  COURT_ORDER: {
    authority: "Competent court of jurisdiction",
    process: "File motion, obtain court order, execute via sheriff/marshal",
  },
  BANK_DISPUTE: {
    authority: "Issuing bank / card network / payments ombudsman",
    process: "Formal dispute via official channel with evidence pack",
  },
  REGISTRAR_UDRP: {
    authority: "ICANN-accredited dispute provider (WIPO/NAF) or ZADNA for .za",
    process: "UDRP/ADR filing per policy, await panel decision",
  },
  PLATFORM_APPEAL: {
    authority: "Platform trust & safety (PayPal, Paystack, GitHub, Replit)",
    process: "Official appeal flow with identity verification",
  },
  LAW_ENFORCEMENT: {
    authority: "SAPS / national cybercrime unit",
    process: "Open case docket, hand evidence pack, follow investigation",
  },
};

/** Hard rule: any channel outside this list is forbidden territory. */
export function assertOfficialChannel(channel: string): asserts channel is RecoveryChannelKind {
  if (!(channel in OFFICIAL_RECOVERY_CHANNELS)) {
    throw new Error(
      `TARS REFUSAL: "${channel}" is not an official recovery channel. ` +
      "The Rhino does not cross into unauthorized territory. Article IV stands."
    );
  }
}
