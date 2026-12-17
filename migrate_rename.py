"""One-time migration: rename "forest reserves" to "planting sites" in MongoDB.

- Collection: forest_reserves  ->  planting_sites
- Field in planting_records: forest_reserve_id  ->  site_id

Run once with:  python migrate_rename.py
Safe to run again: it skips anything already renamed.
"""
import os

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()
client = MongoClient(os.environ["MONGO_URI"], serverSelectionTimeoutMS=5000)
db = client["kenya_forest_tracker"]

# 1. Rename the collection (only if the old one exists and the new one doesn't)
names = db.list_collection_names()
if "forest_reserves" in names and "planting_sites" not in names:
    db["forest_reserves"].rename("planting_sites")
    print("Renamed collection: forest_reserves -> planting_sites")
else:
    print("Collection already renamed (or not found). Skipping.")

# 2. Rename the field in every planting record that still has the old name
result = db["planting_records"].update_many(
    {"forest_reserve_id": {"$exists": True}},
    {"$rename": {"forest_reserve_id": "site_id"}},
)
print(f"Renamed field in {result.modified_count} planting record(s).")
