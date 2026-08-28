
import flask
import sqlite3
from datetime import datetime

from flask import (
    Flask, render_template, request, redirect,
    url_for, session, jsonify, g
)

app = Flask(__name__)
app.secret_key = "green-mart-dev-secret-change-this-in-production"  # TODO: change before deploying

DB_PATH = "database.db"
DELIVERY_FEE = 100
FREE_DELIVERY_THRESHOLD = 1500


# --------------------------------------------------------------------------
# Database helpers
# --------------------------------------------------------------------------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def row_to_product(row):
    """Convert a sqlite3.Row into the plain dict shape the templates expect."""
    return {
        "id": row["id"],
        "name": row["name"],
        "category": row["category"],
        "price": row["price"],
        "unit": row["unit"],
        "stock": row["stock"],
        "low_stock_threshold": row["low_stock_threshold"],
        "image_url": row["image_url"],  # None -> template falls back to logo
        "description": row["description"],
        "sku": row["sku"],
    }


# --------------------------------------------------------------------------
# Cart helpers
# --------------------------------------------------------------------------
def get_cart_dict():
    """Raw session cart: {product_id_str: quantity}"""
    return session.get("cart", {})


def save_cart_dict(cart):
    session["cart"] = cart
    session.modified = True


def get_cart_count():
    return sum(get_cart_dict().values())


def get_cart_items():
    """Join session cart with product rows -> list of dicts for cart.html / checkout.html."""
    cart = get_cart_dict()
    if not cart:
        return []

    db = get_db()
    ids = list(cart.keys())
    placeholders = ",".join("?" * len(ids))
    rows = db.execute(
        f"SELECT * FROM products WHERE id IN ({placeholders})", ids
    ).fetchall()

    items = []
    for row in rows:
        product = row_to_product(row)
        qty = cart.get(str(product["id"]), 0)
        if qty <= 0:
            continue
        items.append({
            "product_id": product["id"],
            "name": product["name"],
            "category": product["category"],
            "image_url": product["image_url"],
            "price": product["price"],
            "quantity": qty,
        })
    return items


def get_cart_subtotal(cart_items=None):
    if cart_items is None:
        cart_items = get_cart_items()
    return sum(item["price"] * item["quantity"] for item in cart_items)


def get_cart_total(subtotal=None):
    if subtotal is None:
        subtotal = get_cart_subtotal()
    delivery = 0 if subtotal >= FREE_DELIVERY_THRESHOLD or subtotal == 0 else DELIVERY_FEE
    return subtotal + delivery


# Make cart_count available to every template automatically (used in base.html)
@app.context_processor
def inject_cart_count():
    return {"cart_count": get_cart_count()}


# --------------------------------------------------------------------------
# Pages
# --------------------------------------------------------------------------
@app.route("/")
def home():
    db = get_db()
    total_products = db.execute("SELECT COUNT(*) FROM products").fetchone()[0]

    featured_rows = db.execute(
        "SELECT * FROM products WHERE stock > 0 ORDER BY id DESC LIMIT 8"
    ).fetchall()
    featured_products = [row_to_product(r) for r in featured_rows]

    category_rows = db.execute(
        "SELECT category, COUNT(*) as cnt FROM products GROUP BY category"
    ).fetchall()
    icon_map = {
        "Fruits & Vegetables": "🥦", "Dairy & Bakery": "🥛", "Pantry Staples": "🌾",
        "Meat & Fish": "🍗", "Beverages": "🧃", "Snacks": "🍪",
    }
    categories = [{
        "name": r["category"],
        "icon": icon_map.get(r["category"], "🛒"),
        "slug": r["category"],
        "count": f"{r['cnt']} items",
    } for r in category_rows]

    return render_template(
        "home.html",
        total_products=total_products,
        featured_products=featured_products,
        categories=categories,
    )


@app.route("/products")
def products():
    db = get_db()
    query = "SELECT * FROM products WHERE 1=1"
    params = []

    q = request.args.get("q", "").strip()
    if q:
        query += " AND name LIKE ?"
        params.append(f"%{q}%")

    category = request.args.get("category", "").strip()
    if category:
        query += " AND category = ?"
        params.append(category)

    max_price = request.args.get("max_price", "").strip()
    if max_price.isdigit():
        query += " AND price <= ?"
        params.append(int(max_price))

    if request.args.get("in_stock"):
        query += " AND stock > 0"

    query += " ORDER BY name ASC"
    rows = db.execute(query, params).fetchall()
    product_list = [row_to_product(r) for r in rows]

    category_rows = db.execute("SELECT DISTINCT category FROM products").fetchall()
    categories = [r["category"] for r in category_rows]

    return render_template("product.html", products=product_list, categories=categories)


@app.route("/product/<int:product_id>")
def product_detail(product_id):
    db = get_db()
    row = db.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    if row is None:
        return "Product not found", 404
    product = row_to_product(row)

    related_rows = db.execute(
        "SELECT * FROM products WHERE category = ? AND id != ? LIMIT 4",
        (product["category"], product_id),
    ).fetchall()
    related_products = [row_to_product(r) for r in related_rows]

    return render_template("product_detail.html", product=product, related_products=related_products)


@app.route("/cart")
def cart():
    cart_items = get_cart_items()
    subtotal = get_cart_subtotal(cart_items)
    total = get_cart_total(subtotal)
    return render_template(
        "cart.html",
        cart_items=cart_items,
        cart_subtotal=subtotal,
        cart_total=total,
    )


@app.route("/checkout")
def checkout():
    cart_items = get_cart_items()
    if not cart_items:
        return redirect(url_for("cart"))
    subtotal = get_cart_subtotal(cart_items)
    total = get_cart_total(subtotal)
    return render_template(
        "checkout.html",
        cart_items=cart_items,
        cart_subtotal=subtotal,
        cart_total=total,
    )


@app.route("/place-order", methods=["POST"])
def place_order():
    cart_items = get_cart_items()
    if not cart_items:
        return redirect(url_for("cart"))

    subtotal = get_cart_subtotal(cart_items)
    delivery_fee = 0 if subtotal >= FREE_DELIVERY_THRESHOLD else DELIVERY_FEE
    total = subtotal + delivery_fee

    full_name = request.form.get("full_name", "").strip()
    phone = request.form.get("phone", "").strip()
    address = request.form.get("address", "").strip()
    city = request.form.get("city", "").strip()
    postal_code = request.form.get("postal_code", "").strip()
    notes = request.form.get("notes", "").strip()
    payment_method = request.form.get("payment_method", "cod")

    db = get_db()
    cur = db.execute(
        """INSERT INTO orders
           (full_name, phone, address, city, postal_code, notes, payment_method, subtotal, delivery_fee, total)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (full_name, phone, address, city, postal_code, notes, payment_method, subtotal, delivery_fee, total),
    )
    order_id = cur.lastrowid

    for item in cart_items:
        db.execute(
            """INSERT INTO order_items (order_id, product_id, product_name, price, quantity)
               VALUES (?, ?, ?, ?, ?)""",
            (order_id, item["product_id"], item["name"], item["price"], item["quantity"]),
        )
        # reduce stock, floor at 0
        db.execute(
            "UPDATE products SET stock = MAX(stock - ?, 0) WHERE id = ?",
            (item["quantity"], item["product_id"]),
        )

    db.commit()

    # stash order summary for the confirmation page, then clear the cart
    session["last_order"] = {
        "order_id": f"#GM-{order_id:06d}",
        "order_date": datetime.now().strftime("%d %b %Y, %I:%M %p"),
        "payment_method": {
            "cod": "Cash on Delivery",
            "card": "Credit / Debit Card",
            "wallet": "Mobile Wallet",
        }.get(payment_method, payment_method),
        "delivery_address": f"{address}, {city}".strip(", "),
        "order_total": total,
        "customer_name": full_name,
    }
    save_cart_dict({})  # empty the cart

    return redirect(url_for("order_success"))


@app.route("/order/success")
def order_success():
    last_order = session.get("last_order")
    if not last_order:
        return redirect(url_for("home"))
    return render_template(
        "order_success.html",
        order_id=last_order["order_id"],
        order_date=last_order["order_date"],
        payment_method=last_order["payment_method"],
        delivery_address=last_order["delivery_address"],
        order_total=last_order["order_total"],
        customer_name=last_order["customer_name"],
        eta="Within 24 hours",
    )


# --------------------------------------------------------------------------
# Cart JSON API (called by static/js/script.js)
# --------------------------------------------------------------------------
@app.route("/cart/add", methods=["POST"])
def cart_add():
    data = request.get_json(silent=True) or {}
    product_id = str(data.get("product_id", "")).strip()
    quantity = int(data.get("quantity", 1) or 1)

    if not product_id:
        return jsonify({"success": False, "error": "product_id required"}), 400

    db = get_db()
    row = db.execute("SELECT stock FROM products WHERE id = ?", (product_id,)).fetchone()
    if row is None:
        return jsonify({"success": False, "error": "product not found"}), 404

    cart = get_cart_dict()
    new_qty = cart.get(product_id, 0) + quantity
    cart[product_id] = min(new_qty, row["stock"]) if row["stock"] else new_qty
    save_cart_dict(cart)

    return jsonify({"success": True, "cart_count": get_cart_count()})


@app.route("/cart/update", methods=["POST"])
def cart_update():
    data = request.get_json(silent=True) or {}
    product_id = str(data.get("product_id", "")).strip()
    quantity = int(data.get("quantity", 1) or 1)

    if not product_id:
        return jsonify({"success": False, "error": "product_id required"}), 400

    cart = get_cart_dict()
    if quantity <= 0:
        cart.pop(product_id, None)
    else:
        cart[product_id] = quantity
    save_cart_dict(cart)

    subtotal = get_cart_subtotal()
    return jsonify({"success": True, "cart_count": get_cart_count(), "subtotal": subtotal})


@app.route("/cart/remove", methods=["POST"])
def cart_remove():
    data = request.get_json(silent=True) or {}
    product_id = str(data.get("product_id", "")).strip()

    cart = get_cart_dict()
    cart.pop(product_id, None)
    save_cart_dict(cart)

    subtotal = get_cart_subtotal()
    return jsonify({"success": True, "cart_count": get_cart_count(), "subtotal": subtotal})


# --------------------------------------------------------------------------
# Admin (basic stub — expand later with real auth + CRUD)
# --------------------------------------------------------------------------
@app.route("/admin/dashboard")
def admin_dashboard():
    db = get_db()
    products_rows = db.execute("SELECT * FROM products ORDER BY id").fetchall()
    all_products = [row_to_product(r) for r in products_rows]
    low_stock = [p for p in all_products if 0 < p["stock"] <= p["low_stock_threshold"]]
    out_of_stock = [p for p in all_products if p["stock"] == 0]
    order_count = db.execute("SELECT COUNT(*) FROM orders").fetchone()[0]

    return f"""
    <h1>Green Mart — Admin (placeholder)</h1>
    <p>{len(all_products)} products · {order_count} orders ·
       {len(low_stock)} low stock · {len(out_of_stock)} out of stock</p>
    <p>Build templates/admin/dashboard.html next to replace this stub.</p>
    """


if __name__ == "__main__":
    app.run(debug=True)
