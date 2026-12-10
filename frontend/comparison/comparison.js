const form = document.querySelector("#search-form");
const results = document.querySelector("#results");
const status = document.querySelector("#status");
const currency = new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR" });
let currentRequest;

function element(tag, text, className) {
    const node = document.createElement(tag);
    if (text) node.textContent = text;
    if (className) node.className = className;
    return node;
}

function renderProduct(product) {
    const card = element("article");
    if (product.image_url) {
        const image = element("img");
        image.src = product.image_url;
        image.alt = product.product_name;
        image.loading = "lazy";
        image.addEventListener("error", () => image.remove(), { once: true });
        card.append(image);
    }
    const content = element("div");
    content.append(element("h2", product.product_name));
    if (!product.prices.length) {
        content.append(element("p", "No platform prices are available for this product."));
    }
    const offers = element("ul", "", "offers");
    for (const offer of product.prices) {
        const best = offer.is_available && Number(offer.price) === Number(product.lowest_price);
        const item = element("li", "", best ? "offer best" : "offer");
        const price = currency.format(offer.price);
        const details = [offer.is_available ? "In stock" : "Out of stock"];
        if (offer.discount_percentage !== null) details.push(`${Number(offer.discount_percentage)}% off`);
        if (offer.delivery_minutes !== null && offer.is_available) {
            details.push(`Delivery in about ${offer.delivery_minutes} min`);
        }
        details.push(`Updated ${new Date(offer.last_updated).toLocaleString()}`);
        item.append(
            element("strong", offer.platform_name),
            element("span", best ? `${price} · Lowest available` : price, "price"),
            element("p", details.join(" · "), "details"),
        );
        offers.append(item);
    }
    content.append(offers);
    card.append(content);
    return card;
}

async function compare() {
    currentRequest?.abort();
    const request = new AbortController();
    currentRequest = request;
    const data = new FormData(form);
    const query = String(data.get("query")).trim();
    results.replaceChildren();
    if (!query) {
        status.textContent = "Enter a product name.";
        return;
    }
    const params = new URLSearchParams({
        query,
        sort_order: data.get("sort_order"),
        available_only: String(data.has("available_only")),
    });
    for (const field of ["min_price", "max_price"]) {
        if (data.get(field) !== "") params.set(field, data.get(field));
    }
    status.textContent = "Searching…";
    try {
        const response = await fetch(`/api/v1/price-comparison/search?${params}`, {
            signal: request.signal,
        });
        const body = await response.json();
        if (!response.ok) {
            throw new Error(typeof body.detail === "string" ? body.detail : "Could not load prices.");
        }
        if (request.signal.aborted) return;
        results.replaceChildren(...body.map(renderProduct));
        status.textContent = body.length
            ? `${body.length} matching product${body.length === 1 ? "" : "s"}`
            : "No products match your search and filters.";
    } catch (error) {
        if (!request.signal.aborted) status.textContent = error.message;
    }
}

form.addEventListener("submit", (event) => {
    event.preventDefault();
    compare();
});
compare();
