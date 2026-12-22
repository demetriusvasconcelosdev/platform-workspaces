from typing import Literal
import yaml
from pydantic import BaseModel, Field, ConfigDict
from web import app


class Workspace(BaseModel):
    model_config = ConfigDict(extra="forbid")
    team: str = Field(pattern="^[a-z][a-z0-9-]{1,22}[a-z0-9]$")
    stage: Literal["dev", "test"]
    size: Literal["small", "medium"]


@app.post("/workspaces/preview", summary="Gerar recurso Crossplane para revisão")
def preview(req: Workspace):
    name = f"ws-{req.team}-{req.stage}"
    manifest = {
        "apiVersion": "platform.example.org/v1alpha1",
        "kind": "XWorkspace",
        "metadata": {"name": name},
        "spec": req.model_dump(),
    }
    return {"namespace": name, "yaml": yaml.safe_dump(manifest, sort_keys=False)}
