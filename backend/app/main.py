from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from app.api.auth import router as auth_router
from app.api.vendor import router as vendor_router
from app.api.admin import router as admin_router
from app.api.products import router as products_router
from app.api.inventory import router as inventory_router
from app.api.customer import router as customer_router
from app.api.categories import router as categories_router
from app.api.product_prices import router as product_prices_router
app = FastAPI(
    title="Quick Commerce Platform",
    description="AI-powered Quick Commerce Aggregator and Multi-Vendor Marketplace",
    version="1.0.0",
)


app.include_router(auth_router, prefix="/api/v1")
app.include_router(vendor_router, prefix="/api/v1")
app.include_router(admin_router, prefix="/api/v1")
app.include_router(products_router, prefix="/api/v1")
app.include_router(inventory_router, prefix="/api/v1")
app.include_router(customer_router, prefix="/api/v1")
app.include_router(categories_router, prefix="/api/v1")
app.include_router(product_prices_router, prefix="/api/v1")

comparison_frontend = Path(__file__).resolve().parents[2] / "frontend"
app.mount("/comparison-assets", StaticFiles(directory=comparison_frontend / "comparison"), name="comparison-assets")


@app.get("/comparison", include_in_schema=False)
def comparison_page():
    return FileResponse(comparison_frontend / "comparison" / "index.html")


@app.get("/health")
def health_check():
    """Check whether the backend service is running."""
    return {
        "status": "healthy",
        "service": "quick-commerce-backend",
    }
