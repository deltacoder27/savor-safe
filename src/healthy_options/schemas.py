from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class Constraint:
    name: str
    restriction_type: str
    rule: str = "exclude"
    severity: str = "not specified"
    evidence: str = ""


@dataclass
class DietaryProfile:
    allergens: list[Constraint] = field(default_factory=list)
    intolerances: list[Constraint] = field(default_factory=list)
    food_restrictions: list[Constraint] = field(default_factory=list)
    preferences: list[Constraint] = field(default_factory=list)
    nutritional_goals: list[Constraint] = field(default_factory=list)
    ambiguities: list[str] = field(default_factory=list)
    confirmed: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Evaluation:
    dish_name: str
    status: str
    identified_conflicts: list[str] = field(default_factory=list)
    potential_concerns: list[str] = field(default_factory=list)
    unknown_information: list[str] = field(default_factory=list)
    preference_matches: list[str] = field(default_factory=list)
    score: float = 0
    explanation: str = ""
