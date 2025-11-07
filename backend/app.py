from flask import Flask, request, jsonify
from flask_pymongo import PyMongo
from bson import ObjectId
import os
from models import doc_to_product

app = Flask(__name__)

MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017/giftshop")
app.config["MONGO_URI"] = MONGO_URL
mongo = PyMongo(app)
db = mongo.db

# Health
@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200

# --- Products ---
@app.route("/products", methods=["GET"])
def list_products():
    q = db.products.find()
    prods = [doc_to_product(p) for p in q]
    return jsonify(prods), 200

@app.route("/products/<prod_id>", methods=["GET"])
def get_product(prod_id):
    p = db.products.find_one({"_id": ObjectId(prod_id)})
    if not p:
        return jsonify({"error": "Not found"}), 404
    return jsonify(doc_to_product(p)), 200

@app.route("/products", methods=["POST"])
def create_product():
    data = request.json
    # required fields: name, price, stock
    if not all(k in data for k in ("name","price")):
        return jsonify({"error":"Missing fields"}), 400
    new = {
        "name": data["name"],
        "description": data.get("description",""),
        "price": float(data["price"]),
        "stock": int(data.get("stock", 0)),
        "image": data.get("image","")
    }
    res = db.products.insert_one(new)
    return jsonify({"id": str(res.inserted_id)}), 201

@app.route("/products/<prod_id>", methods=["PUT"])
def update_product(prod_id):
    data = request.json
    update = {}
    for k in ("name","description","price","stock","image"):
        if k in data:
            update[k] = data[k]
    if "price" in update:
        update["price"] = float(update["price"])
    if "stock" in update:
        update["stock"] = int(update["stock"])
    res = db.products.update_one({"_id": ObjectId(prod_id)}, {"$set": update})
    if res.matched_count == 0:
        return jsonify({"error":"Not found"}), 404
    return jsonify({"message":"updated"}), 200

@app.route("/products/<prod_id>", methods=["DELETE"])
def delete_product(prod_id):
    res = db.products.delete_one({"_id": ObjectId(prod_id)})
    if res.deleted_count == 0:
        return jsonify({"error":"Not found"}), 404
    return jsonify({"message":"deleted"}), 200

# --- Orders ---
@app.route("/orders", methods=["POST"])
def create_order():
    """
    request json:
    {
      "customer": {"name": "...", "email":"...", "address":"..."},
      "items": [{"product_id":"...", "quantity": 2}, ...]
    }
    """
    data = request.json
    if not data or "customer" not in data or "items" not in data:
        return jsonify({"error":"Missing fields"}), 400

    # Validate items and compute total, reduce stock
    items = []
    total = 0.0
    for it in data["items"]:
        pid = it.get("product_id")
        qty = int(it.get("quantity", 0))
        if not pid or qty <= 0:
            return jsonify({"error":"Invalid item"}), 400
        prod = db.products.find_one({"_id": ObjectId(pid)})
        if not prod:
            return jsonify({"error": f"Product {pid} not found"}), 404
        if prod.get("stock",0) < qty:
            return jsonify({"error": f"Not enough stock for {prod['name']}"}), 400
        items.append({
            "product_id": pid,
            "name": prod["name"],
            "price": prod["price"],
            "quantity": qty,
            "subtotal": prod["price"] * qty
        })
        total += prod["price"] * qty

    # Decrement stocks (simple, not transactional)
    for it in items:
        db.products.update_one(
            {"_id": ObjectId(it["product_id"])},
            {"$inc": {"stock": -it["quantity"]}}
        )

    order = {
        "customer": data["customer"],
        "items": items,
        "total": total,
        "status": "PLACED"
    }
    res = db.orders.insert_one(order)
    return jsonify({"order_id": str(res.inserted_id), "total": total}), 201

@app.route("/orders/<order_id>", methods=["GET"])
def get_order(order_id):
    o = db.orders.find_one({"_id": ObjectId(order_id)})
    if not o:
        return jsonify({"error":"Not found"}), 404
    o["_id"] = str(o["_id"])
    return jsonify(o), 200

@app.route("/orders", methods=["GET"])
def list_orders():
    q = db.orders.find()
    out = []
    for o in q:
        o["_id"] = str(o["_id"])
        out.append(o)
    return jsonify(out), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT",8000)))
