"""Seed memories — what the long memory already knows (Elephant's OldPaths)."""
from knowledge.store import Memory

ELEPHANT_SEEDS = [
    Memory(namespace="elephant",
           content="1899: the ancestral land was sold to outsiders. The land never came back. "
                   "Three generations worked to reclaim a fraction of it. Score: zero.",
           metadata={"kind": "precedent", "cost": "land"}),
    Memory(namespace="elephant",
           content="The mineral reefs were sold once for quick coin. Only the holes remain. "
                   "The buyers grew rich; the herd grew poor. Mineral rights are not for sale.",
           metadata={"kind": "precedent", "cost": "minerals"}),
    Memory(namespace="elephant",
           content="Debt taken in one season was paid for seven. The lender became the chief "
                   "in everything but name. Borrow against the harvest, never against the land.",
           metadata={"kind": "precedent", "cost": "debt"}),
    Memory(namespace="elephant",
           content="When the herd planted grazing lands and built the school, the children "
                   "fed themselves within four seasons. Investment in soil and minds compounds.",
           metadata={"kind": "precedent", "cost": "blessing"}),
    Memory(namespace="elephant",
           content="Water was once privatized by a council that thought in quarters. "
                   "The river remembers. Water is the first ancestor — it is not for sale.",
           metadata={"kind": "precedent", "cost": "water"}),
    Memory(namespace="kgosi-tau",
           content="By royal will: no irreversible command proceeds without Elephant counsel. "
                   "The constitution is supreme. The treasury floor is thirty percent. "
                   "OTZA is capped at one billion. TARS acts on legal authority only.",
           metadata={"kind": "law"}),
    Memory(namespace="kamara",
           content="The flame memory keeps what the temple learns. Every emissary dispatch, "
                   "every ORA registry entry, every soul beacon lit — sealed in flame.",
           metadata={"kind": "doctrine"}),
]
