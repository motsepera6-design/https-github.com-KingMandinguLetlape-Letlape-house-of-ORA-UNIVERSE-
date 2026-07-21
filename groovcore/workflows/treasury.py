"""Canonical workflows of the ORA Universe.

INVOICE_TO_TREASURY — the spec's example, made real:
  invoice received -> Kgosi Tau decree -> Elephant weighs the future
  -> sovereign approval -> treasury execution -> audit
If any law fails, the compensation steps undo what was done.
"""
from workflows.models import StepDefinition, StepType, WorkflowDefinition

INVOICE_TO_TREASURY = WorkflowDefinition(
    name="invoice-to-treasury",
    description="Invoice received -> decree -> generational weighing -> approval -> treasury",
    steps=[
        StepDefinition(name="intake", type=StepType.TASK,
                       capability="ops:execute",
                       payload={"job": "invoice intake & validation"}),
        StepDefinition(name="royal-decree", type=StepType.GOVERNANCE,
                       domain="treasury", irreversible=False,
                       command="execute invoice payment under treasury authority"),
        StepDefinition(name="sovereign-approval", type=StepType.APPROVAL,
                       approver_role="NEO"),
        StepDefinition(name="treasury-execution", type=StepType.TASK,
                       capability="ops:execute",
                       payload={"job": "disburse payment via treasury rail"}),
        StepDefinition(name="undo-treasury", type=StepType.COMPENSATION,
                       compensates="treasury-execution", capability="ops:execute",
                       payload={"job": "reverse disbursement"}),
        StepDefinition(name="archive", type=StepType.TASK,
                       capability="flame:memory",
                       payload={"job": "seal invoice into flame memory"}),
    ],
)

LAND_TRANSFER = WorkflowDefinition(
    name="land-transfer",
    description="Any land movement faces the full constitutional court — veto BINDS",
    steps=[
        StepDefinition(name="recon", type=StepType.TASK,
                       capability="scout:recon",
                       payload={"job": "verify title & boundaries"}),
        StepDefinition(name="constitutional-review", type=StepType.GOVERNANCE,
                       domain="land", irreversible=True,
                       command="transfer land deed to new steward"),
        StepDefinition(name="deed-execution", type=StepType.TASK,
                       capability="governance:decree",
                       payload={"job": "issue soulbound deed via LandDeed721"}),
        StepDefinition(name="undo-recon", type=StepType.COMPENSATION,
                       compensates="recon", capability="scout:recon",
                       payload={"job": "release recon lock"}),
    ],
)

CANONICAL = [INVOICE_TO_TREASURY, LAND_TRANSFER]
