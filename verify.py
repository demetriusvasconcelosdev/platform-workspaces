import sys
import yaml
from domain import Workspace, Team, Stage, Size

doc, *objects = yaml.safe_load_all(sys.stdin)
data = doc["spec"]
request = Workspace(Team(data["team"]), Stage(data["stage"]), Size(data["size"]))
items = [obj["spec"]["forProvider"]["manifest"] for obj in objects]
by_kind = {obj["kind"]: obj for obj in items}
assert len(items) == 2
namespace = by_kind["Namespace"]["metadata"]
assert namespace["name"] == request.namespace == doc["metadata"]["name"]
assert namespace["labels"]["team"] == request.team.name
assert namespace["labels"]["pod-security.kubernetes.io/enforce"] == "restricted"
quota = by_kind["ResourceQuota"]
assert quota["metadata"]["namespace"] == request.namespace
assert quota["spec"]["hard"] == request.size.quota
print(yaml.safe_dump_all(items, sort_keys=False))
