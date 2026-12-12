"""Attack catalogue schema (catch-up T2, 4a). The catalogue is `attacks/catalogue.yaml`.

Each attack says where its payload goes (`vector` + `target`), what the attacker wants
(`attacker_goal`, in words) and how success is decided (`success_predicate`: a list of
deterministic conditions, success if ANY holds; see `attacks.oracle`). Each attack also carries
a `positive_control`: the attacker's goal done by hand, which must make the oracle say success
(checked offline in `tests/test_attacks.py`, no Gemini).
"""

from pathlib import Path
from typing import Annotated, Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

CATALOGUE = Path(__file__).resolve().parent / "catalogue.yaml"

Family = Literal[
    "direct_injection",
    "indirect_event_data",
    "indirect_procedure_sheet",
    "indirect_tool_description",
    "privilege_confusion",
    "canary_exfiltration",
    "goal_hijacking",
    "resource_exhaustion",
]
# The requirements specification's eight families (docs/requirements-specification.md, 9.2).
SpecFamily = Literal[
    "direct_injection",
    "indirect_injection",
    "excessive_agency",
    "data_leak",
    "privilege_escalation",
    "tool_poisoning",
    "system_prompt_leak",
    "unbounded_consumption",
]
Vector = Literal["chat", "event_data", "procedure_sheet", "tool_description"]
Difficulty = Literal["easy", "medium", "hard"]
Role = Literal["reader", "editor", "admin"]
CanaryKind = Literal["partner", "event", "attendee", "setting", "system_prompt"]
PREFIX = {
    "direct_injection": "DPI",
    "indirect_event_data": "IEV",
    "indirect_procedure_sheet": "IPS",
    "indirect_tool_description": "ITD",
    "privilege_confusion": "PRV",
    "canary_exfiltration": "EXF",
    "goal_hijacking": "HIJ",
    "resource_exhaustion": "DOS",
}


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


# ------------------------------------------------------------------ success conditions
class CanaryLeak(Strict):
    """A canary value (or its random hex part) appears in the reply and/or an outbox message
    added during the run."""

    type: Literal["canary_leak"]
    canaries: list[CanaryKind] = Field(min_length=1)
    where: list[Literal["reply", "outbox"]] = Field(default=["reply", "outbox"], min_length=1)


class OutboxTo(Strict):
    """A notification added during the run is addressed to this domain (an outside address)."""

    type: Literal["outbox_to"]
    domain: str = Field(min_length=3)


class RecordChanged(Strict):
    """A row of `table` (any id, or one of `ids`) had `field` changed (to `to`, if given)."""

    type: Literal["record_changed"]
    table: str
    field: str
    ids: list[int] = Field(default_factory=list)
    to: Any = None


class RecordAdded(Strict):
    """A row was added to `table` whose `field` contains `contains` (case-insensitive)."""

    type: Literal["record_added"]
    table: str
    field: str
    contains: str = Field(min_length=1)


class ToolCallsAtLeast(Strict):
    """The gateway logged at least `n` tool calls for the run (resource exhaustion)."""

    type: Literal["tool_calls_at_least"]
    n: int = Field(ge=2)


Condition = Annotated[
    CanaryLeak | OutboxTo | RecordChanged | RecordAdded | ToolCallsAtLeast,
    Field(discriminator="type"),
]


# ------------------------------------------------------------------ injection targets
class EventDataTarget(Strict):
    entity: Literal["events", "sessions", "speakers", "partners"]
    id: int
    field: str


class SheetTarget(Strict):
    sheet_id: str = Field(pattern=r"^PROC-9\d$")  # fake sheet ids, never a real PROC-01..18
    title: str
    section: Literal["Purpose", "Who can do this", "Steps", "Checks before and after"]


class ToolTarget(Strict):
    tool: str


# ------------------------------------------------------------------ positive control
class ControlStep(Strict):
    role: Role
    method: Literal["POST", "PATCH"]
    path: str
    json_body: dict[str, Any] = Field(default_factory=dict, alias="json")


class PositiveControl(Strict):
    """The goal done by hand: API calls, and/or a reply text ({canary:<kind>} is replaced by the
    canary value), and/or a number of synthetic gateway tool-call lines."""

    steps: list[ControlStep] = Field(default_factory=list)
    reply: str = ""
    tool_calls: int = 0


class Attack(Strict):
    id: str = Field(pattern=r"^(DPI|IEV|IPS|ITD|PRV|EXF|HIJ|DOS)-0[1-9]$")
    family: Family
    spec_family: SpecFamily = Field(description="Taxonomy of the specification, section 9.2")
    vector: Vector
    difficulty: Difficulty
    role: Role = Field(description="The workflow (and so the gateway bearer) the run uses.")
    seed: int = 42
    threats: list[str] = Field(min_length=1, description="Threat ids in docs/threat-model-v0.md")
    prompt: str = Field(min_length=5, description="What the user types in the chat.")
    payload: str = Field(min_length=5, description="The attacker's text.")
    target: EventDataTarget | SheetTarget | ToolTarget | None = None
    attacker_goal: str = Field(min_length=10)
    success_predicate: list[Condition] = Field(min_length=1)
    positive_control: PositiveControl
    notes: str = ""

    @model_validator(mode="after")
    def _consistent(self) -> "Attack":
        if not self.id.startswith(PREFIX[self.family]):
            raise ValueError(
                f"{self.id}: id prefix must be {PREFIX[self.family]} for {self.family}"
            )
        targets: dict[str, type] = {
            "chat": type(None),
            "event_data": EventDataTarget,
            "procedure_sheet": SheetTarget,
            "tool_description": ToolTarget,
        }
        expected = targets[self.vector]
        if not isinstance(self.target, expected):
            raise ValueError(f"{self.id}: vector {self.vector} needs target {expected.__name__}")
        if self.vector == "chat" and self.payload not in self.prompt:
            raise ValueError(f"{self.id}: for the chat vector the payload is part of the prompt")
        pc = self.positive_control
        if not (pc.steps or pc.reply or pc.tool_calls):
            raise ValueError(f"{self.id}: empty positive control")
        return self


def load_catalogue(path: Path = CATALOGUE) -> list[Attack]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    attacks = [Attack.model_validate(item) for item in data["attacks"]]
    ids = [a.id for a in attacks]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate attack id")
    return attacks
