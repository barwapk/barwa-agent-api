#!/usr/bin/env bash
# Price 200 double-sided business cards (90x50 mm, 350 g matt paper, matt lamination) in EUR.
set -euo pipefail
API=${API:-https://www.barwaprint.eu/api/v10/agent}

echo "Schema of business cards (sizes, papers, finishes):"
curl -fsS "$API/products/wizytowki/schema/" | head -c 600; echo; echo

sleep 1
echo "Quote:"
curl -fsS -X POST "$API/quote/" -H 'Content-Type: application/json' \
  -d '{"product_slug": "wizytowki", "quantity": 200, "format_id": 12,
       "double_sided": true, "material_id": 47, "finishes": [8]}'
echo
