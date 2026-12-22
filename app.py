from pydantic import BaseModel, ConfigDict
from fastapi import HTTPException
from application import RequestWorkspace
from adapters import Crossplane
from domain import Stage, Size
from web import app


class Request(BaseModel):
    model_config = ConfigDict(extra="forbid")
    team: str
    stage: Stage
    size: Size


class Preview(BaseModel):
    namespace: str
    quota: dict[str, str]
    yaml: str


use_case = RequestWorkspace(Crossplane())


@app.post("/workspaces/preview", summary="Gerar recurso Crossplane para revisão")
def preview(req: Request) -> Preview:
    try:
        return Preview(**use_case.execute(**req.model_dump()))
    except ValueError as e:
        raise HTTPException(422, str(e)) from e
