import requests
from bs4 import BeautifulSoup

session = requests.Session()
session.headers["User-Agent"] = "Mozilla/5.0"
response = session.get("https://www.reece.com.au/search?query=basin%20wrench", timeout=20)
soup = BeautifulSoup(response.text, "html.parser")
print("tiles", len(soup.select(".product-tile")))
for tile in soup.select(".product-tile")[:10]:
    link = tile.select_one('a[href*="/product/"]')
    print("title=", repr(tile.get("title")))
    print("text=", repr(link.get_text(" ", strip=True) if link else None))
    print("href=", repr(link.get("href") if link else None))
