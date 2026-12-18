"""All the MongoDB code for Miti Log: connecting, reading, adding, updating and deleting."""

from pymongo import MongoClient

DATABASE_NAME = "kenya_forest_tracker"


def connect(uri):
    """Connect to MongoDB and return the database. Fails early if it can't be reached."""
    client = MongoClient(uri, serverSelectionTimeoutMS=5000)
    client.admin.command("ping")
    return client[DATABASE_NAME]


# ---------- Planting sites ----------

def get_sites(db):
    """Return every planting site as a list."""
    return list(db["planting_sites"].find())


def add_site(db, name, county, location):
    """Save a new planting site."""
    db["planting_sites"].insert_one({"name": name, "county": county, "location": location})


def update_site(db, site_id, name, county, location):
    """Change the name, county and location of one site."""
    db["planting_sites"].update_one(
        {"_id": site_id},
        {"$set": {"name": name, "county": county, "location": location}},
    )


def count_records_for_site(db, site_id):
    """How many planting records point to this site (used to block deleting it)."""
    return db["planting_records"].count_documents({"site_id": site_id})


def restore_site(db, document):
    """Put a deleted site back exactly as it was, with the same ID (used by Undo)."""
    db["planting_sites"].insert_one(document)


def delete_site(db, site_id):
    """Remove one site. The app only calls this when the site has no planting records."""
    db["planting_sites"].delete_one({"_id": site_id})


# ---------- Planting records ----------

def get_records(db):
    """Return every planting record as a list."""
    return list(db["planting_records"].find())


def add_record(db, document):
    """Save a new planting record (a dictionary from PlantingRecord.to_document())."""
    db["planting_records"].insert_one(document)


def update_record(db, record_id, document):
    """Replace the details of one planting record with a checked, updated version."""
    db["planting_records"].update_one({"_id": record_id}, {"$set": document})


def delete_record(db, record_id):
    """Remove one planting record."""
    db["planting_records"].delete_one({"_id": record_id})


def restore_record(db, document):
    """Put a deleted record back exactly as it was, with the same ID (used by Undo)."""
    db["planting_records"].insert_one(document)
