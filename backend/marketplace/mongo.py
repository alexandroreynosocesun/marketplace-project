from django import db
from pymongo import MongoClient
from bson import ObjectId
import os   

usuario = "Alexandro"
password = "calamardo"
cluster = "alex.nmh8k.mongodb.net"

uri = f"mongodb+srv://{usuario}:{password}@{cluster}/?retryWrites=true&w=majority&appName=Alex"
client = MongoClient(uri)
mongo_db = client["Marketplace"]
productos_collection = mongo_db["Productos"]