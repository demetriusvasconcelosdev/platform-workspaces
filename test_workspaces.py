from fastapi.testclient import TestClient
from app import app
import yaml

c = TestClient(app)


def request(**changes):
    return c.post(
        "/workspaces/preview",
        json={"team": "dados", "stage": "dev", "size": "small"} | changes,
    )


def test_contract():
    r = request().json()
    assert r["namespace"] == "ws-dados-dev"
    assert yaml.safe_load(r["yaml"])["spec"]["size"] == "small"
    assert request(size="medium").json()["namespace"] == r["namespace"]
    assert request(stage="test").json()["namespace"] != r["namespace"]


def test_policy():
    for bad in [
        {"stage": "prod"},
        {"team": "a-"},
        {"team": "../x"},
        {"team": "TI"},
        {"size": "large"},
        {"cpu": 3},
    ]:
        assert request(**bad).status_code == 422
