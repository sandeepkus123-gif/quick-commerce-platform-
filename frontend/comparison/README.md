# Task 1 price comparison

## Run the demo

Point the backend's `DATABASE_URL` at a local PostgreSQL demo database. From the project root in PowerShell:

```powershell
cd backend
.\venv\Scripts\python.exe -B -m alembic upgrade head
.\venv\Scripts\python.exe -B refresh_comparison_prices.py --demo
.\venv\Scripts\python.exe -B -m uvicorn app.main:app
```

Open `http://127.0.0.1:8000/comparison`. Search for milk, salt, atta, oil, or Maggi. For milk, Zepto should show ₹32 as the lowest price and Blinkit should show ₹34. Set the maximum to ₹33 to see only Zepto. Search for Maggi and enable **In stock only** to hide its unavailable Zepto offer.

The seed creates five sample products and ten offers. Demo platforms are labeled **(demo)**, and the product images, delivery estimates and discounts are illustrative. Running the seed again refreshes the existing demo offers.

## Import prices from a permitted source

Run `python refresh_comparison_prices.py --source PATH_OR_HTTPS_URL` from `backend`. An authorized provider export or an approved connector can supply the same JSON shape as [the sample fixture](../../backend/comparison_demo.json). Supply `name` and `unit` for the existing canonical catalog product, `platform`, `platform_product_name`, and `price`. The optional fields include `original_price`, `discount_percentage`, `is_available`, `image_url`, `product_url`, and `delivery_minutes`. Use an absolute image URL for provider data. Prices are in INR.

The importer matches the normalized name and pack size and rejects ambiguous or missing matches. It validates the feed before committing any changes. For HTTPS feeds, return one JSON object with an `offers` array and an optional same-origin `next` URL. The client follows pagination, uses timeouts, and retries transient failures and HTTP 429 responses with bounded waits.

For scheduled refreshes, configure Windows Task Scheduler to run the same import command with the backend directory as its working directory, using the refresh interval allowed by the provider. For providers that require authentication or a different response schema, supply an authorized export or normalize their response in a connector before import.
