import yaml
from domain import Workspace


class Crossplane:
    def render(self, resource: Workspace) -> str:
        manifest = {
            "apiVersion": "platform.example.org/v1alpha1",
            "kind": "XWorkspace",
            "metadata": {"name": resource.namespace},
            "spec": {
                "team": resource.team.name,
                "stage": resource.stage.value,
                "size": resource.size.value,
            },
        }
        return yaml.safe_dump(manifest, sort_keys=False)
