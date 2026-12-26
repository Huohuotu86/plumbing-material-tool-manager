import json
from pathlib import Path

path = Path(r"C:\Users\Administrator\orca\projects\plumbing-material-tool-manager\app\reece-exact-images.cache.json")
data = json.loads(path.read_text(encoding="utf-8"))
matches = [(name, match) for name, match in data.items() if match]
print("cache entries", len(data))
print("matched", len(matches))
for name, match in matches:
    print(name, "|", match["matchTitle"], "|", match["sku"])
