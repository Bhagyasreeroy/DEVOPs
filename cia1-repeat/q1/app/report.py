"""One-time inventory report: reads the catalogue through the bookstore Service."""
import json, os, urllib.request

url = os.environ.get("BOOKSTORE_URL", "http://bookstore") + "/api/books"
books = json.load(urllib.request.urlopen(url, timeout=10))
print(f"Inventory report from {url}")
print(f"{'Title':34} {'Author':22} {'Price':>7} {'Stock':>6}")
for b in books:
    print(f"{b['title']:34} {b['author']:22} {b['price']:7.2f} {b['stock']:6d}")
total = sum(b["price"] * b["stock"] for b in books)
low = [b["title"] for b in books if b["stock"] < 5]
print(f"\nTitles: {len(books)}  Copies: {sum(b['stock'] for b in books)}  Stock value: Rs {total:,.2f}")
print("Low stock:", ", ".join(low) if low else "none")
