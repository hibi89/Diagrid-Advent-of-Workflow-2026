from pathlib import Path
import json

cases = json.loads(Path("cases.json").read_text())
html = (
    Path("view.html").read_text(encoding="utf8").replace("DATASET", json.dumps(cases))
)
Path("AFTERIMAGE.html").write_text(html, encoding="utf8")
print("Executed", sum(t["orders"] for t in cases), "fixture orderings")
for row in cases:
    print(row["case"], row["classification"], row["orders"])
