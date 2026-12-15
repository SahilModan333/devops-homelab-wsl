"""Verify the provisioned dashboard against the local WSL Docker engine."""
import json
import math
import subprocess
from urllib.parse import urlencode
from urllib.request import urlopen


def fetch(path):
    with urlopen("http://127.0.0.1:3308/api/" + path, timeout=10) as response:
        return json.load(response)


names = set(subprocess.check_output(
    ["docker", "compose", "ps", "--format", "{{.Name}}"], text=True
).splitlines())
panels = fetch("dashboards/uid/lab-resources")["dashboard"]["panels"]
web = fetch("dashboards/uid/home-lab")["dashboard"]["panels"]
if len(panels) != 13 or len(web) != 6 or len(names) != 6:
    raise SystemExit("Expected six running services and both dashboards")
panels.extend(web)
for panel in panels:
    target = panel["targets"][0]
    query = urlencode({"query": target["expr"]})
    rows = fetch("datasources/proxy/uid/lab/api/v1/query?" + query)["data"]["result"]
    title = panel["title"]
    if not rows or not all(math.isfinite(float(r["value"][1])) for r in rows):
        raise SystemExit(f"{title} has missing or invalid samples")
    if target["legendFormat"] == "{{name}}":
        actual = {r["metric"]["name"] for r in rows}
        if actual != names:
            raise SystemExit(f"{title} differs from docker ps for {actual ^ names}")
    expected = {"Active containers": len(names), "Exporters online / 2": 2, "HTTP health": 1, "HTTP response": 200}
    if title in expected and float(rows[0]["value"][1]) != expected[title]:
        raise SystemExit(f"Unexpected {title} count")
    print(f"OK  {title} ({len(rows)} series)")

