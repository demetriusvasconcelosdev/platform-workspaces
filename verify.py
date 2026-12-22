import sys
import yaml
from app import Workspace, preview

doc, *objects = yaml.safe_load_all(sys.stdin)
request = Workspace.model_validate(doc["spec"])
expected = preview(request)["namespace"]
items = [obj["spec"]["forProvider"]["manifest"] for obj in objects]
by_kind = {obj["kind"]: obj for obj in items}
assert len(items) == 2
assert by_kind["Namespace"]["metadata"]["name"] == expected == doc["metadata"]["name"]
quota = by_kind["ResourceQuota"]
assert quota["metadata"]["namespace"] == expected
factor = 1 if request.size == "small" else 2
assert quota["spec"]["hard"] == {
    "requests.cpu": str(factor),
    "requests.memory": f"{2 * factor}Gi",
    "pods": str(5 * factor),
}
print(yaml.safe_dump_all(items, sort_keys=False))
