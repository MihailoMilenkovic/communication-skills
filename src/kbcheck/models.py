"""The frontmatter of each kind of entry, and the typed references between them.

Each entry is a Markdown file whose YAML frontmatter is one of the models
below. Its folder decides its kind: `tactics/rule-of-thumb.md` must parse as a
`Tactic`. A reference names another entry by its repository path without
`.md`, for example `theory/01-structure-preserving-maps`, and its annotation
says which kinds it may point at. `kbcheck.check` resolves each one.
"""

import datetime
from enum import StrEnum
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, StringConstraints, model_validator


class Kind(StrEnum):
    THEORY = "theory"
    PRINCIPLE = "principle"
    PATTERN = "pattern"
    TACTIC = "tactic"
    FORM = "form"
    CATALOGUE = "catalogue"
    COUNTEREXAMPLE = "counterexample"
    SOURCE = "source"
    EXPERIMENT = "experiment"
    READER_CARD = "reader-card"
    INTENT_CARD = "intent-card"


class Evidence(StrEnum):
    """How strong the support for a tactic is.

    E0 is our own opinion, E1 one expert practitioner's rule, E2 a widely
    praised exemplar or a consensus of experts, E3 a controlled study, E4
    replicated studies or a meta-analysis, and B one of our own backtests.
    """

    E0 = "E0"
    E1 = "E1"
    E2 = "E2"
    E3 = "E3"
    E4 = "E4"
    BACKTEST = "B"


class Taste(StrEnum):
    GOOD = "good"
    BAD = "bad"


class ExperimentStatus(StrEnum):
    PLANNED = "planned"
    DONE = "done"


class GapBehavior(StrEnum):
    """What a reader does where the text is silent.

    It sets the price of a gap in the rate-distortion model: a reader who
    stops loses the rest of the message, one who asks costs the sender a
    round trip, and one who guesses acts on a plausible error. An agent
    guesses, so its brief must leave fewer gaps than a person's page.
    """

    STOPS = "stops"
    ASKS = "asks"
    GUESSES = "guesses"


class RefTo:
    """Marks a reference field with the kinds that its targets may have."""

    def __init__(self, *kinds: Kind) -> None:
        self.kinds = frozenset(kinds)


RefPath = Annotated[str, StringConstraints(pattern=r"^[a-z0-9-]+(/[a-z0-9-]+)+$")]
NonEmpty = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]

TheoryRef = Annotated[RefPath, RefTo(Kind.THEORY)]
PrincipleRef = Annotated[RefPath, RefTo(Kind.PRINCIPLE)]
PatternRef = Annotated[RefPath, RefTo(Kind.PATTERN)]
CatalogueRef = Annotated[RefPath, RefTo(Kind.CATALOGUE)]
SourceRef = Annotated[RefPath, RefTo(Kind.SOURCE)]
ExperimentRef = Annotated[RefPath, RefTo(Kind.EXPERIMENT)]
FoundationRef = Annotated[RefPath, RefTo(Kind.THEORY, Kind.PRINCIPLE)]
ViolatedRef = Annotated[RefPath, RefTo(Kind.PATTERN, Kind.PRINCIPLE)]


class Entry(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    title: NonEmpty


class Sourced(Entry):
    """An entry that must cite a web source, a source note, or one of our experiments."""

    links: list[HttpUrl] = []
    notes: list[SourceRef] = []
    experiments: list[ExperimentRef] = []

    @model_validator(mode="after")
    def _require_a_source(self) -> "Sourced":
        if not (self.links or self.notes or self.experiments):
            raise ValueError("cite at least one source in `links`, `notes`, or `experiments`")
        return self


class Theory(Sourced):
    kind: Literal[Kind.THEORY]
    predictions: Annotated[list[NonEmpty], Field(min_length=1)]


class Principle(Entry):
    kind: Literal[Kind.PRINCIPLE]
    derives_from: Annotated[list[TheoryRef], Field(min_length=1)]


class Pattern(Entry):
    kind: Literal[Kind.PATTERN]
    examples: Annotated[list[CatalogueRef], Field(min_length=1)]
    realizes: list[PrincipleRef] = []


class Tactic(Sourced):
    kind: Literal[Kind.TACTIC]
    evidence: Evidence
    patterns: Annotated[list[PatternRef], Field(min_length=1)]
    # Empty means that no principle explains the tactic yet: a gap in the theory.
    principles: list[PrincipleRef] = []

    @model_validator(mode="after")
    def _backtest_cites_its_experiment(self) -> "Tactic":
        if self.evidence is Evidence.BACKTEST and not self.experiments:
            raise ValueError("evidence `B` needs the backtest in `experiments`")
        return self


class Form(Entry):
    kind: Literal[Kind.FORM]
    derives_from: Annotated[list[FoundationRef], Field(min_length=1)]
    links: list[HttpUrl] = []
    notes: list[SourceRef] = []


class Catalogue(Sourced):
    kind: Literal[Kind.CATALOGUE]
    patterns: list[PatternRef] = []


class Counterexample(Sourced):
    kind: Literal[Kind.COUNTEREXAMPLE]
    violates: list[ViolatedRef] = []


class Source(Entry):
    kind: Literal[Kind.SOURCE]
    url: HttpUrl
    author: NonEmpty
    year: Annotated[int, Field(ge=1000, le=datetime.date.today().year)]


class Experiment(Entry):
    kind: Literal[Kind.EXPERIMENT]
    status: ExperimentStatus
    question: NonEmpty


class ReaderCard(Entry):
    kind: Literal[Kind.READER_CARD]
    who: NonEmpty
    knows: NonEmpty
    decides: NonEmpty
    time: NonEmpty
    medium: NonEmpty
    # What one more idea costs this reader, such as "high: thirty seconds of attention".
    price: NonEmpty
    at_gap: GapBehavior


class TasteExample(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    taste: Taste
    example: NonEmpty


class IntentCard(Entry):
    """What a person wants, in the form from which an agent can regenerate their decisions.

    `priorities` is ordered: the first item wins a trade-off against the second.
    """

    kind: Literal[Kind.INTENT_CARD]
    purpose: NonEmpty
    end_state: NonEmpty
    constraints: Annotated[list[NonEmpty], Field(min_length=1)]
    priorities: Annotated[list[NonEmpty], Field(min_length=2)]
    non_goals: Annotated[list[NonEmpty], Field(min_length=1)]
    taste: Annotated[list[TasteExample], Field(min_length=1)]
    asks: Annotated[list[NonEmpty], Field(min_length=1)]


Frontmatter = Annotated[
    Theory
    | Principle
    | Pattern
    | Tactic
    | Form
    | Catalogue
    | Counterexample
    | Source
    | Experiment
    | ReaderCard
    | IntentCard,
    Field(discriminator="kind"),
]


# The model of each kind, so that an entry validates against the model of its folder.
MODELS: dict[Kind, type[Entry]] = {
    Kind.THEORY: Theory,
    Kind.PRINCIPLE: Principle,
    Kind.PATTERN: Pattern,
    Kind.TACTIC: Tactic,
    Kind.FORM: Form,
    Kind.CATALOGUE: Catalogue,
    Kind.COUNTEREXAMPLE: Counterexample,
    Kind.SOURCE: Source,
    Kind.EXPERIMENT: Experiment,
    Kind.READER_CARD: ReaderCard,
    Kind.INTENT_CARD: IntentCard,
}
