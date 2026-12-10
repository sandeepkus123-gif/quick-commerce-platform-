# Quick Commerce Platform

Quick Commerce Platform combines a grocery price comparison page with a multi-vendor marketplace. Shoppers can compare stored offers across quick-commerce platforms or order from the marketplace catalog. Both frontends use the same FastAPI backend.

## Technologies

| Layer | Technology |
|---|---|
| Marketplace frontend | React, Vite, JavaScript, and CSS. Vite builds separate HTML page entries. |
| Price comparison frontend | HTML, CSS, and vanilla JavaScript, served by FastAPI |
| Backend | Python, FastAPI, Uvicorn, and Pydantic |
| Database | PostgreSQL, SQLAlchemy, Psycopg, and Alembic |
| Authentication | JWT bearer tokens and bcrypt password hashing |
| Tests | Python `unittest` and Node.js `node:test` |

## Implemented features

### Task 1 · Price comparison

- Search products by name and compare stored platform offers, with product images, prices, discounts, availability, update timestamps, and delivery estimates when supplied.
- Highlight the lowest available price and filter or sort offers by price.
- Load the workbook’s five mock products and ten offers. The demo labels both platforms as demo data.
- Normalize simulated provider records offline and import compatible local JSON or permitted HTTPS feeds. Product matching recognizes equivalent pack sizes such as `500 ml` and `0.5 L`.

**Real Blinkit and Zepto integration has not been verified.** The offline adapters use simulated input contracts. See the [provider integration guide](backend/PROVIDER_INTEGRATION.md) and the [local refresh guide](backend/PRICE_REFRESH.md).

### Task 2 · Multi-vendor marketplace

| Role | Implemented workflows |
|---|---|
| Customer | Register and sign in, browse product listings and details, search and apply category filters, manage a tab-session cart, check out, and view their own order history. Checkout calculates the final price and verifies stock on the server. |
| Vendor | Apply from a customer account, see the initial pending status, and use the vendor workspace after approval. Approved vendors can list, create, edit, and delete their own active products, set prices and stock, view their order items and subtotals, and update order status. |
| Admin | View dashboard counts, review and approve or reject vendors, view active and inactive products and change visibility, manage categories, and list orders. |

The comparison seed does not create the workbook’s stocked two-vendor marketplace demo. To exercise checkout locally, use separate vendor accounts, approve them, and add products with positive stock. The workbook demo requires at least two vendors with products and at least five purchasable products.

Vendor stock is displayed after an update because there is no inventory read endpoint. The vendor workspace receives a common access denial for unapproved vendors, so it cannot distinguish pending from rejected after reload. Vendor order views show each vendor’s items under a shared customer order. Commission calculation and a settlement status update exist in the backend. Payment processing and actual payouts are outside the current implementation.

### Task 3 · Backend and database

- SQLAlchemy models and Alembic migrations cover Users, Vendors, Products, Categories, Inventory, Orders, Order Items, Payments, Commissions, Product Prices, and Platforms.
- FastAPI exposes the implemented REST operations under `/api/v1`. Products and categories have create, read, update, and delete routes. Other resources expose the operations used by their workflows. Payments have a model and repository without a public REST endpoint.
- JWT authentication, role and ownership checks, Pydantic validation, and controlled responses for expected product and category conflicts support the marketplace. Checkout checks the combined quantity per product before deducting stock.

## Project structure

```text
quick-commerce-platform/
├── README.md
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── repositories/
│   │   ├── schemas/
│   │   └── services/
│   ├── migrations/
│   ├── tests/
│   ├── .env.example
│   ├── alembic.ini
│   ├── requirements.txt
│   ├── create_admin.py
│   ├── seed_categories.py
│   ├── comparison_demo.json
│   ├── normalize_comparison_feed.py
│   └── refresh_comparison_prices.py
└── frontend/
    ├── comparison/             # FastAPI-served comparison page and assets
    └── marketplace/
        ├── index.html
        ├── package.json
        ├── package-lock.json
        ├── vite.config.js
        ├── src/                # React pages, components, contexts, and API services
        └── tests/
```

## Set up and run the backend

The commands below use PowerShell. The local workspace uses Python 3.13 and Node.js 22.20. Use a running PostgreSQL server and a PostgreSQL user authorized to create tables in the project database.

From the project root, create the backend virtual environment if it is missing, then install the pinned backend dependencies:

```powershell
cd backend
if (-not (Test-Path .\venv\Scripts\python.exe)) { py -3.13 -m venv venv }
.\venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

### Database and environment settings

Create the database in PostgreSQL before applying migrations. For example, run this SQL from a PostgreSQL client connected as a user with permission to create databases:

```sql
CREATE DATABASE quick_commerce_db;
```

Edit `backend/.env` to point to that database. The example template includes `DATABASE_URL`. Add `SECRET_KEY` manually if you copied the template.

```dotenv
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/quick_commerce_db
SECRET_KEY=REPLACE_WITH_A_RANDOM_SECRET
```

| Setting | Required | Purpose |
|---|---|---|
| `DATABASE_URL` | Yes | PostgreSQL connection URL used by the app and Alembic. URL-encode special characters in the password. |
| `SECRET_KEY` | Yes | JWT signing key. Use a private random value. |
| `ALGORITHM` | No | Defaults to `HS256`. |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | No | Defaults to `30`. |

To generate a local signing key, run `.\venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(32))"` from `backend/`. Keep the actual `.env` private.

From `backend/`, apply the existing migrations and start FastAPI:

```powershell
.\venv\Scripts\python.exe -B -m alembic upgrade head
.\venv\Scripts\python.exe -B -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Open [FastAPI documentation](http://127.0.0.1:8000/docs). The same server serves the [price comparison page](http://127.0.0.1:8000/comparison).

### Optional local demo data

Use the commands below only against a local database intended for demo data. Run the commands you need from `backend/`.

```powershell
.\venv\Scripts\python.exe -B seed_categories.py
.\venv\Scripts\python.exe -B create_admin.py
.\venv\Scripts\python.exe -B refresh_comparison_prices.py --demo
```

The first command seeds category names. The second prompts for an admin account. The third loads the workbook comparison fixture under a single pending demo vendor, without checkout inventory. See the [comparison demo guide](frontend/comparison/README.md) for example searches.

## Set up and run the marketplace frontend

With FastAPI running, open another PowerShell terminal at the project root:

```powershell
cd frontend/marketplace
npm.cmd ci
npm.cmd run dev
```

Open [the marketplace](http://127.0.0.1:5173/) or the local URL printed by Vite. The dev server proxies `/api/v1` and `/comparison-assets` to FastAPI at `http://127.0.0.1:8000`. The comparison page runs through FastAPI and needs no separate npm command.

## Run tests

From `backend/` with `.env` configured:

```powershell
.\venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

From `frontend/marketplace/` after installing the frontend dependencies:

```powershell
node --test
npm.cmd run build
```

The backend suite includes in-memory database tests. The frontend suite checks API request contracts and session state with mocked data. The Vite build verifies that the marketplace page entries compile.
