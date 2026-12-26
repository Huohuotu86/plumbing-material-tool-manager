import json
import re
from pathlib import Path

repo = Path(r"C:\Users\Administrator\orca\projects\plumbing-material-tool-manager")
cache = json.loads((repo / "app" / "reece-exact-images.cache.json").read_text(encoding="utf-8"))

def clean(value):
    return re.sub(r"[^a-z0-9]+", " ", str(value or "").lower()).replace(" degree ", " ").strip()

def size_tokens(value):
    return set(re.findall(r"\b\d+(?:\.\d+)?\s*(?:mm|cm)\b", clean(value)))

def is_high_confidence(name, match):
    if not match:
        return False
    query = clean(name)
    title = clean(match["matchTitle"])
    if not query or not title:
        return False

    reject_terms = (
        "mixer tap socket set",
        "spirit level 1240",
        "drill bit set 10 piece",
        "under floor heat mat",
        "pivoting work light",
        "pressure test pump bucket",
        "kado arc towel ladder",
        "bag of rags",
    )
    if any(term in title for term in reject_terms):
        return False

    query_sizes = size_tokens(name)
    title_sizes = size_tokens(match["matchTitle"])
    if query_sizes:
        if not query_sizes.issubset(title_sizes):
            return False
        if len(re.findall(r"\b\d+(?:\.\d+)?\s*mm\b", name)) >= 2:
            for size in re.findall(r"\b\d+(?:\.\d+)?\s*mm\b", name):
                if size.replace(" ", "") not in re.findall(r"\b\d+(?:\.\d+)?\s*mm\b", clean(match["matchTitle"]).replace(" ", "")):
                    return False

    query_tokens = set(query.split())
    title_tokens = set(title.split())
    if not query_sizes:
        if query_tokens != title_tokens:
            return False

    for common in (" valve ", " elbow ", " tee ", " coupling ", " reducer ", " end cap ", " adaptor ", " socket ", " bend ", " junction ", " trap ", " ring ", " stop ", " strainer ", " tap ", " pit "):
        if common in " " + query + " " and common not in " " + title + " ":
            return False
    return True

matches = {name: match for name, match in cache.items() if is_high_confidence(name, match)}
(repo / "app" / "reece-exact-images.json").write_text(
    json.dumps(matches, ensure_ascii=False, indent=2),
    encoding="utf-8",
)
print("verified matches", len(matches), "from", len(cache))
