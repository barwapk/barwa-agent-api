"""Minimal barwa.pl agent API client: pick a product, read its schema, get a quote.

Standard library only. Usage: python quote.py
"""
import json
import time
import urllib.error
import urllib.request

API = "https://www.barwaprint.eu/api/v10/agent"


def call(path, body=None):
    req = urllib.request.Request(
        f"{API}/{path}",
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST" if body is not None else "GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        # 400 = the configuration is invalid; the body names the field to fix.
        raise SystemExit(f"HTTP {e.code}: {e.read().decode()}")


products = call("products/")["products"]
cards = next(p for p in products if p["slug"] == "wizytowki")
print(f"{cards['name']}: from {cards['min_quantity']} pcs, {cards['url']}")

time.sleep(1)  # be gentle: limits are per client IP
schema = call("products/wizytowki/schema/")
size = schema["size"]["formats"][0]                        # 90x50mm
paper = schema["options"]["material"]["choices"][0]        # 350 g matt
laminations = next(g for g in schema["options"]["finishes"]["groups"] if g["group_id"] == 3)
matt = next(c for c in laminations["choices"] if "matt" in c["name"])

time.sleep(1)
quote = call("quote/", {
    "product_slug": "wizytowki",
    "quantity": 200,
    "format_id": size["id"],
    "double_sided": True,
    "material_id": paper["id"],
    "finishes": [matt["id"]],
})
print(f"200 x {size['name']}, {paper['name']}, {matt['name']} lamination: "
      f"{quote['price_brutto']} {quote['currency']} gross, ready in {quote['delivery_days']} working day(s)")
print("Order here:", quote["matched_product"]["url"])
