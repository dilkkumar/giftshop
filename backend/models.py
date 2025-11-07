# simple helpers for converting ObjectId
from bson import ObjectId

def oid_str(oid):
    return str(oid)

def doc_to_product(doc):
    return {
        "id": oid_str(doc["_id"]),
        "name": doc.get("name"),
        "description": doc.get("description"),
        "price": doc.get("price"),
        "stock": doc.get("stock", 0),
        "image": doc.get("image", "")
    }
