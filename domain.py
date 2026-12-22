import re
from dataclasses import dataclass
from enum import StrEnum


class Stage(StrEnum):
    DEVELOPMENT = "dev"
    TEST = "test"


class Size(StrEnum):
    SMALL = "small"
    MEDIUM = "medium"

    @property
    def quota(self) -> dict[str, str]:
        units = 1 if self is Size.SMALL else 2
        return {
            "requests.cpu": str(units),
            "requests.memory": f"{2 * units}Gi",
            "pods": str(5 * units),
        }


@dataclass(frozen=True)
class Team:
    name: str

    def __post_init__(self):
        if not re.fullmatch(r"[a-z][a-z0-9-]{1,22}[a-z0-9]", self.name):
            raise ValueError("Identificador do time inválido")


@dataclass(frozen=True)
class Workspace:
    team: Team
    stage: Stage
    size: Size

    @property
    def namespace(self):
        return f"ws-{self.team.name}-{self.stage.value}"
