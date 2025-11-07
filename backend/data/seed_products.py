# run this to seed sample products locally (requires pymongo)
from pymongo import MongoClient
client = MongoClient("mongodb://localhost:27017")
db = client.giftshop
products = [
    {"name":"Handmade Mug","description":"Ceramic mug with custom print","price":249.0,"stock":50,"image":""},
    {"name":"Gift Box - Small","description":"Curated gift box for birthdays","price":799.0,"stock":20,"image":""},
    {"name":"Scented Candle","description":"Soy candle - lavender","price":199.0,"stock":100,"image":""}
]
db.products.delete_many({})
db.products.insert_many(products)
print("Seeded")
