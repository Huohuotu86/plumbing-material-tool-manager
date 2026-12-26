import json
from pathlib import Path

repo = Path(r"C:\Users\Administrator\orca\projects\plumbing-material-tool-manager")
matches = json.loads((repo / "app" / "reece-exact-images.json").read_text(encoding="utf-8"))
payload = json.dumps(matches, ensure_ascii=False, separators=(",", ":"))
(repo / "app" / "reece-exact-images.js").write_text(
    "(function(root){'use strict';root.ReeceExactImages=" + payload + ";})(globalThis);\n",
    encoding="utf-8",
)
