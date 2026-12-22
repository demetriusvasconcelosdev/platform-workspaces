from typing import Protocol
from domain import Workspace, Team, Stage, Size


class Renderer(Protocol):
    def render(self, resource: Workspace) -> str: ...


class RequestWorkspace:
    def __init__(self, renderer: Renderer):
        self.renderer = renderer

    def execute(self, team: str, stage: str, size: str):
        workspace = Workspace(Team(team), Stage(stage), Size(size))
        return {
            "namespace": workspace.namespace,
            "quota": workspace.size.quota,
            "yaml": self.renderer.render(workspace),
        }
