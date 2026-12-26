import json
import re
import time
from pathlib import Path
from urllib.parse import quote

import requests
from bs4 import BeautifulSoup

STATE = Path(r"C:\Users\Administrator\Downloads\plumbing-state-before-images.json")
OUT = Path(r"C:\Users\Administrator\orca\projects\plumbing-material-tool-manager\app\reece-exact-images.json")
CACHE = OUT.with_suffix(".cache.json")
session = requests.Session()
session.headers.update({"User-Agent": "Mozilla/5.0 (compatible; plumbing catalog image verifier)"})


def clean(value):
    return re.sub(r"[^a-z0-9]+", " ", str(value or "").lower()).strip()


def english_name(value):
    ascii_name = value.encode("ascii", "ignore").decode("ascii")
    return clean(ascii_name)


def product_image(url):
    response = session.get(url, timeout=20)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    candidates = []
    for img in soup.select("#product-detail-page img[src*=\"digitalassets.reecegroup.com.au\"]"):
        src = img.get("src", "").strip()
        alt = clean(img.get("alt", ""))
        if not src:
            continue
        if any(word in src.lower() or word in alt for word in ("logo", "warranty", "brand", "brochure", "guide", "hero")):
            continue
        candidates.append(src)
    if not candidates:
        return None
    for src in candidates:
        if "web_1200x900" in src.lower():
            return src
    return candidates[0]


def find_exact_match(item_name):
    query = english_name(item_name)
    if not query:
        return None
    url = "https://www.reece.com.au/search?query=" + quote(query)
    response = session.get(url, timeout=20)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    hits = {}
    for tile in soup.select(".product-tile"):
        title = tile.get("title", "").strip()
        href = tile.select_one("a[href*=\"/product/\"]")
        code = tile.get("data-product-code", "").strip()
        if not title or not href:
            continue
        title_clean = clean(title)
        query_tokens = set(query.split())
        title_tokens = set(title_clean.split())
        if not query_tokens.issubset(title_tokens):
            continue
        query_sizes = set(re.findall(r"\b\d+(?:\.\d+)?(?:mm|cm)\b", query))
        title_sizes = set(re.findall(r"\b\d+(?:\.\d+)?(?:mm|cm)\b", title_clean))
        if query_sizes != (query_sizes & title_sizes):
            continue
        key = title_clean
        hits[key] = (title, code, "https://www.reece.com.au" + href["href"].split("?")[0])
    if len(hits) != 1:
        return None
    title, code, product_url = next(iter(hits.values()))
    image_url = product_image(product_url)
    if not image_url:
        return None
    return {
        "itemName": item_name,
        "matchTitle": title,
        "sku": code,
        "sourceUrl": product_url,
        "imageUrl": image_url,
    }


state = json.loads(STATE.read_text(encoding="utf-8"))
cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
matches = {}
missing = [item for item in state["items"] if not item.get("imageUrl")]

for index, item in enumerate(missing, 1):
    name = item["name"]
    if name in cache:
        matches[name] = cache[name]
        continue
    try:
        match = find_exact_match(name)
    except requests.RequestException:
        match = None
    cache[name] = match
    if match:
        matches[name] = match
        print("MATCH", name)
    if index % 25 == 0:
        CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
        print("PROGRESS", index, "/", len(missing), "MATCHES", len(matches))
    time.sleep(0.12)

CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
OUT.write_text(json.dumps(matches, ensure_ascii=False, indent=2), encoding="utf-8")
print("RESULT missing=", len(missing), "matches=", len(matches))
