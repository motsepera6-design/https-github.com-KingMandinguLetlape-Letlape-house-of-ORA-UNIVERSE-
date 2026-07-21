"""The Court — canonical agent manifests for the ORA Universe.

Order of authority (FIVE_BEASTS_PROTOCOL):
Papa Kgosi (human sovereign) -> Kgosi Tau -> Elephant -> Rhino/Buffalo/Cheetah
Kamara runs the temple runtime. NEO (K-144) arrives in Phase 3.
"""
from orchestrator.models import AgentManifest, AgentKind

COURT: list[AgentManifest] = [
    AgentManifest(
        name="kgosi-tau", kind=AgentKind.SOVEREIGN,
        endpoint="alutha-alpha/kgosi-tau",
        capabilities=[
            "governance:decree", "governance:command", "courage:lock",
            "constitution:guard", "pride:align",
        ],
        max_concurrent_tasks=5,
        description="Royal authority. Binding decrees. Constitution supreme. "
                    "No irreversible command without Elephant counsel."),
    AgentManifest(
        name="elephant", kind=AgentKind.MEMORY,
        endpoint="alutha-alpha/elephant-ai",
        capabilities=[
            "memory:recall", "memory:pattern-detect", "veto:generational",
            "counsel:weigh-future", "precedent:lookup",
        ],
        max_concurrent_tasks=8,
        description="Deep memory & generational wisdom. VETOES any command that "
                    "mortgages future generations. What the long memory says, stands."),
    AgentManifest(
        name="rhino", kind=AgentKind.SECURITY,
        endpoint="alutha-alpha/rhino-ai",
        capabilities=[
            "security:enforce", "security:recover", "hellwatch:scan",
            "incident:respond", "tars:legal-review",
        ],
        max_concurrent_tasks=10,
        description="Security, enforcement & recovery. Seven horns. Hellwatch never sleeps. "
                    "TARS is legal-only."),
    AgentManifest(
        name="buffalo", kind=AgentKind.OPERATIONS,
        endpoint="alutha-alpha/buffalo-ai",
        capabilities=[
            "ops:execute", "ops:momentum-lock", "herd:coordinate",
            "infra:maintain", "load:carry",
        ],
        max_concurrent_tasks=20,
        description="Collective strength, operations & momentum. Six pillars. "
                    "The herd moves as one."),
    AgentManifest(
        name="cheetah", kind=AgentKind.SPEED,
        endpoint="alutha-alpha/cheetah-ai",
        capabilities=[
            "scout:recon", "strike:fast-task", "escalate:handoff",
            "intel:rapid-scan",
        ],
        max_concurrent_tasks=15,
        description="Speed & precision. Strike, escalate, hand off, disengage. "
                    "Never fights a war — only wins the moment."),
    AgentManifest(
        name="kamara", kind=AgentKind.RUNTIME,
        endpoint="kamara-temple-os",
        capabilities=[
            "temple:invoke", "emissary:dispatch", "ora:registry",
            "flame:memory", "voice:interface",
        ],
        max_concurrent_tasks=12,
        description="Temple runtime. Eight emissaries, flame memory, ORA asset "
                    "registry, soul beacons."),
]
