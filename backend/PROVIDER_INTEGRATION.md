# Task 1 · Integrate a permitted provider feed

**Verified locally:** The offline adapters convert simulated inputs into the existing `FeedPage` schema. The reader accepts that schema from a local JSON file or an HTTPS feed, and the importer matches offers to existing catalog products. **Still to demonstrate:** An authorized Blinkit sample and an authorized Zepto sample, their actual field mappings, and a refresh using the permitted data. The adapter input fields are illustrative contracts, not provider API specifications.

## Collect and inspect a sample

For each provider, use a documented API that the provider has authorized your account to use, or request a JSON export through an approved account or partner channel. Follow the provider's issued connection instructions, permitted fields, and rate limits. If access has not been granted, use the simulated adapter tests to demonstrate normalization. Keep credentials outside the repository and remove credentials and customer information from samples used in the walkthrough.

Open the local JSON sample and identify the listing array, a stable listing ID, and the continuation field if it is paginated. Compare an available listing with an explicitly unavailable listing for the same delivery area. Record the JSON paths, types, money units, pack sizes, and missing-value rules. Check whether each page or export is a full snapshot or an incremental update. A local schema inspection can start by printing the top-level type and keys without printing the payload:

```powershell
# From backend/. The filename is a placeholder for an authorized sample.
& '.\venv\Scripts\python.exe' -B -c "import json; from pathlib import Path; d=json.loads(Path('authorized-sample.json').read_bytes()); print(type(d).__name__, list(d) if isinstance(d, dict) else '')"
```

## Map the verified fields

Translate the authorized sample into the adapter's **illustrative input shape**, or into `FeedPage` directly if an approved connector already produces normalized JSON. Keep source-specific translation separate from the importer.

| Verified source value | Illustrative adapter field and normalized result |
|---|---|
| Stable listing ID, title, and pack size | Map the ID to Blinkit's `listing_id` or Zepto's `sku` in the illustrative contract. Use it in a local catalog map to select the existing product's `name` and `unit`. Map the source title through `title` or `display_name` to `platform_product_name`. Verify that listings from both sources refer to the same pack size. |
| Selling price and optional original price | The illustrative Blinkit adapter expects integer paise and the illustrative Zepto adapter expects INR strings. Convert from the units confirmed by the source, using decimal arithmetic. The normalized `price` and `original_price` are INR. |
| Availability | Map an explicit source value to the Blinkit adapter's boolean `in_stock` or to the Zepto adapter's `available` / `unavailable` state. Both produce `is_available`. Flag unknown stock for review. |
| Optional listing details | Map confirmed values to `discount_percentage`, `image_url`, `product_url`, and `delivery_minutes` where supplied. Use permitted absolute image and product URLs. |

The adapters emit platform names `Blinkit` and `Zepto`. The provenance label is separate. `--source-kind authorized` is a caller declaration and does not authenticate a feed.

## Handle pages, limits, and unavailable offers

- For a raw API, follow the pagination and retry rules in that provider's documentation. The current reader understands only *already-normalized* HTTPS pages with an `offers` array and optional `next` link on the same configured origin. It rejects repeated page URLs and caps the run at 100 pages. For a local export, assemble all approved pages into one complete normalized JSON object and omit `next`.
- The normalized HTTPS reader uses a 15-second timeout and up to three attempts on transient network failures and HTTP 429, 500, 502, 503, or 504. It uses a short backoff or honors an integer `Retry-After` up to 60 seconds. For longer waits, other retry formats, or other HTTP errors, the run stops. Check authorization on 401 or 403 responses and use the provider's permitted refresh cadence.
- Mark confirmed unavailable offers as `is_available: false`. Require explicit availability before import because the generic schema defaults omitted values to `true`. If a record has no valid positive price, flag it for review. The importer leaves offers that are absent from a later feed as they were and records import time in `last_updated`. Confirm how the provider signals unavailable listings and stale observations before treating a refresh as current stock data.

## Validate offline before any import

From `backend/`, pass an export translated to the selected adapter's illustrative input shape and a JSON catalog map keyed by listing ID. The example paths below are placeholders. For simulated inputs, use `--source-kind simulated`.

```powershell
& '.\venv\Scripts\python.exe' -B normalize_comparison_feed.py blinkit 'approved-mapped-export.json' 'catalog-map.json' --source-kind authorized
```

Replace `blinkit` with `zepto` for that adapter. The command validates output with `FeedPage` and prints it without opening a database session. Review the emitted `offers` for explicit stock, positive prices, original prices at or above selling prices, and one offer per canonical product and platform. Compare the mapped names and pack sizes against an approved catalog reference. The importer enforces unique catalog matches and duplicate-offer checks when it runs.

Once a permitted sample from each provider has been mapped and reconciled, demonstrate both sources against a test catalog and verify a scheduled run using the [Windows refresh guide](PRICE_REFRESH.md). Keep simulated output out of production.
