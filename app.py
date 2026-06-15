from flask import Flask, render_template, request, redirect, url_for, jsonify
import json, os, uuid
from datetime import datetime
import socket

app = Flask(__name__)

DATA_FILE = "orders.json"

def load_orders():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE) as f:
            return json.load(f)
    return []

def save_orders(orders):
    with open(DATA_FILE, "w") as f:
        json.dump(orders, f, indent=2)

PRODUCTS = [
    {"id": 1, "name": "Strawberry Amigurumi", "price": 18, "emoji": "🍓", "category": "amigurumi", "badge": "Bestseller", "rating": 4.9, "reviews": 87},
    {"id": 2, "name": "Market Tote Bag",       "price": 34, "emoji": "👜", "category": "bags",      "badge": None,         "rating": 4.8, "reviews": 43},
    {"id": 3, "name": "Sunflower Wall Hanging", "price": 28, "emoji": "🌻", "category": "home",      "badge": "New",        "rating": 5.0, "reviews": 12},
    {"id": 4, "name": "Ribbed Beanie",          "price": 22, "emoji": "🧢", "category": "wearables", "badge": None,         "rating": 4.7, "reviews": 60},
    {"id": 5, "name": "Mini Bear Keychain",     "price": 12, "emoji": "🐻", "category": "amigurumi", "badge": "Sale",       "rating": 4.9, "reviews": 112},
    {"id": 6, "name": "Granny Square Vest",     "price": 55, "emoji": "🧥", "category": "wearables", "badge": "New",        "rating": 4.8, "reviews": 19},
    {"id": 7, "name": "Boho Plant Hanger",      "price": 16, "emoji": "🪴", "category": "home",      "badge": None,         "rating": 4.6, "reviews": 34},
    {"id": 8, "name": "Crochet Bucket Bag",     "price": 42, "emoji": "🪣", "category": "bags",      "badge": "Bestseller", "rating": 4.9, "reviews": 51},
]

@app.route("/")
def index():
    return render_template("index.html", products=PRODUCTS)

@app.route("/shop")
def shop():
    category = request.args.get("category", "all")
    if category == "all":
        products = PRODUCTS
    else:
        products = [p for p in PRODUCTS if p["category"] == category]
    return render_template("shop.html", products=products, category=category)

@app.route("/product/<int:product_id>")
def product(product_id):
    p = next((p for p in PRODUCTS if p["id"] == product_id), None)
    if not p:
        return redirect(url_for("shop"))
    return render_template("product.html", product=p)

@app.route("/order", methods=["GET", "POST"])
def order():
    if request.method == "POST":
        orders = load_orders()
        product_id = int(request.form.get("product_id", 0))
        product = next((p for p in PRODUCTS if p["id"] == product_id), None)
        new_order = {
            "id": str(uuid.uuid4())[:8].upper(),
            "product_id": product_id,
            "product_name": product["name"] if product else "Unknown",
            "product_emoji": product["emoji"] if product else "🧶",
            "customer_name": request.form.get("customer_name"),
            "email": request.form.get("email"),
            "address": request.form.get("address"),
            "color_preference": request.form.get("color_preference", ""),
            "notes": request.form.get("notes", ""),
            "quantity": int(request.form.get("quantity", 1)),
            "total": (product["price"] if product else 0) * int(request.form.get("quantity", 1)),
            "status": "received",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        orders.append(new_order)
        save_orders(orders)
        return redirect(url_for("order_confirmation", order_id=new_order["id"]))
    product_id = request.args.get("product_id", 1, type=int)
    product = next((p for p in PRODUCTS if p["id"] == product_id), PRODUCTS[0])
    return render_template("order.html", product=product, products=PRODUCTS)

@app.route("/order/confirmation/<order_id>")
def order_confirmation(order_id):
    orders = load_orders()
    order = next((o for o in orders if o["id"] == order_id), None)
    return render_template("confirmation.html", order=order)

@app.route("/orders")
def orders():
    all_orders = load_orders()
    return render_template("orders.html", orders=reversed(all_orders))

@app.route("/custom", methods=["GET", "POST"])
def custom():
    if request.method == "POST":
        orders = load_orders()
        new_order = {
            "id": str(uuid.uuid4())[:8].upper(),
            "product_id": None,
            "product_name": f"Custom: {request.form.get('item_type')}",
            "product_emoji": "✨",
            "customer_name": request.form.get("customer_name"),
            "email": request.form.get("email"),
            "address": request.form.get("address", "TBD"),
            "color_preference": request.form.get("colors"),
            "notes": request.form.get("description"),
            "quantity": 1,
            "total": 0,
            "status": "quote_requested",
            "deadline": request.form.get("deadline", ""),
            "budget": request.form.get("budget"),
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        orders.append(new_order)
        save_orders(orders)
        return redirect(url_for("order_confirmation", order_id=new_order["id"]))
    return render_template("custom.html")

@app.route("/api/products")
def api_products():
    return jsonify(PRODUCTS)

@app.route("/api/orders")
def api_orders():
    return jsonify(load_orders())

@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "service": "KnitNook"
    })

@app.route("/info")
def info():
    return jsonify({
        "hostname": socket.gethostname(),
        "timestamp": datetime.now().isoformat()
    })

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port, debug=False)
