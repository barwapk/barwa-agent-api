# barwa.pl Agent API & MCP server

**Let AI agents price and plan real print jobs.**
[barwa.pl](https://www.barwa.pl) is an online digital print shop in Białystok, Poland, shipping across Europe
([barwaprint.eu](https://www.barwaprint.eu) in English, [barwa-druck.de](https://www.barwa-druck.de) in German).
This repository documents two public, read-only interfaces that expose the shop's live catalogue and
pricing engine to AI agents:

| Interface | Endpoint | Best for |
|---|---|---|
| **MCP server** | `https://mcp.barwa.pl/mcp` (Streamable HTTP) | Claude, ChatGPT, Cursor and any MCP client |
| **REST API** | `https://www.barwaprint.eu/api/v10/agent/` | Your own code, scripts, custom agents |

No account, no API key. Prices come from **the same engine as the calculator on the website**, so a quote
from an agent is the price a customer pays.

---

## What an agent can do

- Browse **47 print products**: business cards, flyers, posters, labels and stickers, books, brochures,
  calendars, boxes, envelopes, roll-up banners, UV printing on rigid materials and more.
- **Match a need to products** from a plain-language description ("something for a trade fair").
- Read a product's **pricing schema**: allowed sizes, quantities, papers, single/double-sided, page counts, finishes.
- Get an **exact quote**: net and gross price, VAT, delivery time and parcel weight.
- Check **shipping** costs and free-shipping thresholds.
- Get **print-file requirements** (bleed, margins, colour) and **preflight a PDF** against a product size.

## Quick start: MCP

**Claude Code**

```bash
claude mcp add --transport http barwa https://mcp.barwa.pl/mcp
```

**Claude (desktop / web)**: Settings → Connectors → *Add custom connector* → URL `https://mcp.barwa.pl/mcp`.

**Cursor, VS Code and other clients** (`mcp.json`), see [`examples/mcp.json`](examples/mcp.json):

```json
{ "mcpServers": { "barwa": { "url": "https://mcp.barwa.pl/mcp" } } }
```

Then ask, for example: *"How much are 200 double-sided business cards with matt lamination, delivered to Germany?"*

### MCP tools

| Tool | What it does |
|---|---|
| `list_products` | Products with links and minimum quantities |
| `recommend_product` | Products matching a described customer need (`purpose`) |
| `get_product_pricing_schema` | Every quotable parameter of one product (`product_slug`) |
| `get_quote` | Exact price for a configuration built from the schema |
| `get_shipping_info` | Shipping cost thresholds and free-shipping threshold |
| `get_file_specs` | Print-file requirements, incl. exact pixel sizes for AI-generated artwork |

## Quick start: REST

The API is self-describing: `GET /api/v10/agent/` returns the endpoint list, workflow and limits as JSON.

```bash
# 1. pick a product
curl https://www.barwaprint.eu/api/v10/agent/products/

# 2. read what can be configured
curl https://www.barwaprint.eu/api/v10/agent/products/wizytowki/schema/

# 3. price a configuration (only ids taken from the schema)
curl -X POST https://www.barwaprint.eu/api/v10/agent/quote/ \
  -H 'Content-Type: application/json' \
  -d '{"product_slug": "wizytowki", "quantity": 200, "format_id": 12,
       "double_sided": true, "material_id": 47, "finishes": [8]}'
```

Response (abridged):

```json
{
  "product_slug": "wizytowki",
  "quantity": 200,
  "currency": "EUR",
  "price_netto": 15.0,
  "price_brutto": 18.45,
  "vat_rate": 23.0,
  "delivery_days": 1,
  "weight_g": "330.00",
  "matched_product": { "url": "https://www.barwaprint.eu/business-cards-13/?..." }
}
```

Runnable examples: [`examples/quote.sh`](examples/quote.sh) (curl) and [`examples/quote.py`](examples/quote.py)
(Python, standard library only).

### Endpoints

All paths are relative to `/api/v10/agent/`.

| Method | Path | Description |
|---|---|---|
| GET | `` | Self-description: endpoints, workflow, rate limits |
| GET | `products/` | Product list (slug, name, URL, minimum quantity) |
| GET | `products/{slug}/schema/` | Pricing schema: options, limits and their ids |
| GET | `recommend/?purpose=…` | Products matching a free-text need |
| POST | `quote/` | Exact price (JSON). HTTP 400 errors name the field to fix |
| GET | `shipping/?country=…&weight_g=…` | Shipping methods, costs, free-shipping thresholds |
| GET | `file-specs/{slug}/` | How to prepare the print file |
| POST | `check-file/` | PDF preflight against the product size (multipart; the file is not stored) |
| GET | `my-orders/` | The signed-in customer's orders (browser agents with a customer session only) |

### Language and currency

The same API is served on every shop domain; the domain decides language and currency.

| Domain | Language | Currency |
|---|---|---|
| `www.barwaprint.eu` | English | EUR |
| `www.barwa-druck.de` | German | EUR |
| `www.barwa.pl` | Polish | PLN |

Product slugs are the same everywhere. Some field names and explanatory notes are in Polish
(for example `liczba_wzorow` = number of designs in one run).

## How a good agent uses it

1. **Never guess ids.** Build the quote only from values in the product's schema. Unknown values return HTTP 400
   with the field to fix; read it and correct the request.
2. **Respect minimums and steps.** Each product has a minimum quantity, and some round quantities to a step
   (the quote then returns the rounded quantity and a warning).
3. **Send the customer to the product page** (`matched_product.url`) to upload files and order. Ordering itself
   happens on the website.
4. **Mind the limits** (per client IP): 600 reads/hour, 120 quotes/hour, 10 file checks/day.
   On HTTP 429, wait for `Retry-After`; do not retry in a loop.

## Status

- In production since 2026, used by customers' AI assistants for real quotes.
- Read-only by design: no orders, payments or personal data through the API.
- Not available: `llms.txt`, `.well-known/ai-plugin.json`. Use `GET /api/v10/agent/` or the MCP server.

## Contact

Questions, ideas or a higher limit for your integration: **barwa@barwa.pl**.

Code examples in this repository are MIT-licensed. The API itself is a service of barwa.pl and may change;
the self-description endpoint always reflects the current version.
