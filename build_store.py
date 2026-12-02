import html
import json
from pathlib import Path


def render_product_card(product: dict) -> str:
    pid = html.escape(product["id"])
    name = html.escape(product["name"])
    category = html.escape(product["category"])
    desc = html.escape(product["description"])
    dims = html.escape(product["dimensions"])
    finish = html.escape(product["finish"])
    price = f"${product['price']:.2f}"
    in_stock = product.get("in_stock", True)
    image_path = product.get("image", "")

    badge = (
        '<span class="tag-pill">Ready to Ship</span>'
        if in_stock
        else '<span class="tag-pill custom">Made to Order</span>'
    )

    # Check if local image file exists; otherwise render a clean SVG placeholder
    if image_path and Path(image_path).exists():
        media_html = f'<img src="{html.escape(image_path)}" alt="{name}" loading="lazy" />'
    else:
        media_html = f"""
        <svg width="100%" height="100%" viewBox="0 0 320 240" preserveAspectRatio="xMidYMid slice">
          <rect width="320" height="240" fill="#e5d3b7"/>
          <path d="M0 40 Q160 25 320 45 M0 95 Q160 115 320 90 M0 165 Q160 145 320 175"
                stroke="#cfa976" stroke-width="3" fill="none" opacity="0.6"/>
          <text x="160" y="118" text-anchor="middle" font-family="Georgia, serif"
                font-size="16" font-weight="bold" fill="#4a2810">{name}</text>
          <text x="160" y="140" text-anchor="middle" font-family="sans-serif"
                font-size="11" fill="#6b3b18">Add photo at {html.escape(image_path or 'images/')}</text>
        </svg>
        """

    action_btn = (
        f'<button class="btn btn-primary" style="width:100%; justify-content:center;" '
        f'onclick="addToCart(\'{pid}\')">Add to Cart</button>'
        if in_stock
        else f'<button class="btn" style="width:100%; justify-content:center;" '
        f'onclick="addToCart(\'{pid}\')">Request Custom Build</button>'
    )

    return f"""
    <article class="card" data-category="{category}">
      <div class="card-media">
        {badge}
        {media_html}
      </div>
      <div class="card-body">
        <div class="card-top">
          <h3 class="card-title">{name}</h3>
          <span class="card-price">{price}</span>
        </div>
        <p class="card-desc">{desc}</p>
        <div class="card-specs">
          <div><strong>Size:</strong> {dims}</div>
          <div><strong>Finish:</strong> {finish}</div>
        </div>
        {action_btn}
      </div>
    </article>
    """


def build_site():
    base_dir = Path(__file__).parent
    data = json.loads((base_dir / "products.json").read_text(encoding="utf-8"))
    template = (base_dir / "template.html").read_text(encoding="utf-8")

    store = data["store"]
    cards_html = "\n".join(render_product_card(p) for p in data["products"])

    replacements = {
        "{{ BRAND_NAME }}": html.escape(store["brand_name"]),
        "{{ INITIALS }}": html.escape(store["initials"]),
        "{{ TAGLINE }}": html.escape(store["tagline"]),
        "{{ LOCATION }}": html.escape(store["location"]),
        "{{ CONTACT_EMAIL }}": html.escape(store["contact_email"]),
        "{{ VENMO_HANDLE }}": html.escape(store["venmo_handle"]),
        "{{ ETSY_URL }}": html.escape(store["etsy_url"]),
        "{{ PRODUCT_CARDS_HTML }}": cards_html,
        "{{ STORE_JSON }}": json.dumps(data, indent=2),
    }

    output = template
    for key, val in replacements.items():
        output = output.replace(key, val)

    out_file = base_dir / "index.html"
    out_file.write_text(output, encoding="utf-8")
    print(f"Built {out_file.name} with {len(data['products'])} products.")


if __name__ == "__main__":
    build_site()