import { v4 as uuid } from "uuid";
import { EventBus } from "./EventBus";
import { rhinoConfig, CONSTITUTIONAL_ARTICLES } from "../config/rhino.config";
import { ThreatEvent, ThreatLevel, ChargeOrder, RhinoConfig } from "../types";
import { NeoSentinel } from "../agents/NeoSentinel";
import { NearoOracle } from "../agents/NearoOracle";
import { MandinguGuardian } from "../agents/MandinguGuardian";
import { HellWarden } from "../agents/HellWarden";
import { KhensiAuditor } from "../agents/KhensiAuditor";
import { KhumoVaultKeeper } from "../agents/KhumoVaultKeeper";
import { ResegoMessenger } from "../agents/ResegoMessenger";
import { TARSService } from "../tars/TARSService";

const BANNER = String.raw`
   ██████╗ ██╗  ██╗██╗███╗   ██╗ ██████╗      █████╗ ██╗
   ██╔══██╗██║  ██║██║████╗  ██║██╔═══██╗    ██╔══██╗██║
   ██████╔╝███████║██║██╔██╗ ██║██║   ██║    ███████║██║
   ██╔══██╗██╔══██║██║██║╚██╗██║██║   ██║    ██╔══██║██║
   ██║  ██║██║  ██║██║██║ ╚████║╚██████╔╝    ██║  ██║██║
   ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝╚═╝  ╚═══╝ ╚═════╝     ╚═╝  ╚═╝╚═╝
   ALUTHA ALPHA · HELLWATCH + TARS · MANDINGU NETWORK v3.0
`;

/**
 * RhinoCore — the living security organism of Alutha Alpha.
 * Thick hide. Sharp horn. Ancient resilience. The territory is never unwatched.
 */
export class RhinoCore {
  private readonly bus = new EventBus();
  private readonly config: RhinoConfig = rhinoConfig;

  readonly sentinel = new NeoSentinel(this.bus);
  readonly oracle = new NearoOracle(this.bus);
  readonly guardian = new MandinguGuardian(this.bus);
  readonly warden = new HellWarden(this.bus);
  readonly auditor = new KhensiAuditor(this.bus);
  readonly vaultKeeper = new KhumoVaultKeeper(this.bus);
  readonly messenger = new ResegoMessenger(this.bus);
  readonly tars = new TARSService(this.bus);

  private threatLevel: ThreatLevel = "GRAZING";
  private anomalies = 0;

  boot(): void {
    console.log(BANNER);
    console.log("  The Rhino wakes. Thick-skinned. Territorial. Ancient.");
    console.log(`  Territory : ${this.config.territory}`);
    console.log(`  Treasury  : ${this.config.treasury}`);
    console.log(`  ${CONSTITUTIONAL_ARTICLES.LAND}`);
    console.log("  ── THE SEVEN HORNS SOUND ──");

    const horns = [this.sentinel, this.oracle, this.guardian, this.warden, this.auditor, this.vaultKeeper, this.messenger];
    horns.forEach((h) => h.boot());

    this.bus.on("threat:detected", (e: ThreatEvent) => this.onThreat(e));

    this.messenger.broadcast("All horns online. The land is claimed. Hellwatch is eternal.");
    console.log("  ── RHINO AI OPERATIONAL ──\n");
  }

  private onThreat(event: ThreatEvent): void {
    this.anomalies += 1;
    if (this.anomalies >= this.config.deepScentThreshold && this.threatLevel !== "RED_MODE") {
      this.threatLevel = "RED_MODE";
      console.log("  [RED MODE] Anomaly threshold crossed. The herd stamps in formation.");
      this.bus.emit("redmode:engaged", `Deep Scent threshold (${this.config.deepScentThreshold}) crossed`);
    }
  }

  /** THE CHARGE — decisive, coordinated, constitutional enforcement. */
  charge(target: string, reason: string): ChargeOrder {
    console.log(`\n  ══ THE CHARGE ══`);
    console.log(`  Target: ${target} | Reason: ${reason}`);

    if (!this.guardian.judge(`charge(${target})`)) {
      throw new Error("Charge refused by Mandingu Guardian: unconstitutional.");
    }

    const order: ChargeOrder = {
      target,
      reason,
      issuedAt: Date.now(),
      participatingHorns: ["Neo Sentinel", "Hell Warden", "Mandingu Guardian"],
    };
    if (order.participatingHorns.length < this.config.chargeMinHorns) {
      throw new Error("Charge refused: not enough horns mustered.");
    }

    this.bus.emit("charge:ordered", order);
    this.sentinel.scan(target);
    this.warden.detain(target, reason);
    this.messenger.broadcast(`Charge complete on ${target}. The land remembers.`);
    console.log(`  ══ CHARGE COMPLETE ══\n`);
    return order;
  }

  status(): Record<string, unknown> {
    return {
      threatLevel: this.threatLevel,
      anomaliesTracked: this.anomalies,
      wardenHeld: this.warden.heldCount(),
      tarsRefusals: this.tars.refusalCount(),
      horns: [this.sentinel, this.oracle, this.guardian, this.warden, this.auditor, this.vaultKeeper, this.messenger].map((h) => h.status()),
    };
  }
}

export { uuid };
