# Kenya Forest Tracker
# A simple app that helps forest reserves keep track of the trees they plant,
# e.g. for community charity events.

# FOREST RESERVE: ID, NAME, COUNTY, LOCATION
# PLANTING RECORD: ID, FOREST RESERVE, DATE, NUMBER OF TREES PLANTED

import os
import streamlit as st
from pymongo import MongoClient
from dotenv import load_dotenv
from datetime import datetime

# Page settings (must be the first Streamlit command)
st.set_page_config(page_title="Kenya Forest Tracker", page_icon="🌳")

# Load environment variables
load_dotenv()

# Get MongoDB connection string
mongo_uri = os.environ.get("MONGO_URI")

if not mongo_uri:
    st.error("MONGO_URI is not set.")
    st.stop()

# Connect to MongoDB
client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)

try:
    client.admin.command("ping")
except Exception as e:
    st.error(f"MongoDB connection failed: {e}")
    st.stop()

db = client["kenya_forest_tracker"]
forest_reserves = db["forest_reserves"]
planting_records = db["planting_records"]


def finish(message):
    """Remember a success message, then reload the page so tables show the change."""
    st.session_state["flash"] = message
    st.rerun()


# Load the data once per page load
reserves = list(forest_reserves.find())
records = list(planting_records.find())
reserve_names_by_id = {reserve["_id"]: reserve["name"] for reserve in reserves}


def record_label(record):
    """A readable name for a planting record, e.g. 'Karura — 2026-09-20 — 50 trees'."""
    reserve_name = reserve_names_by_id.get(record["forest_reserve_id"], "Unknown reserve")
    return f"{reserve_name} — {record['date'].strftime('%Y-%m-%d')} — {record['trees_planted']} trees"


# Header
st.title("🌳 Kenya Forest Tracker")
st.caption("Keep track of trees planted by forest reserves.")

# Show the message saved by finish(), once
if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))

tab_reserves, tab_planting, tab_manage = st.tabs(
    ["🏞️ Forest Reserves", "🌱 Planting Records", "⚙️ Manage"]
)

# ---------- Tab 1: Forest reserves ----------
with tab_reserves:
    st.subheader("Register a forest reserve")

    with st.form("register_reserve", clear_on_submit=True, enter_to_submit=False):
        col1, col2, col3 = st.columns(3)
        name = col1.text_input("Name")
        county = col2.text_input("County")
        location = col3.text_input("Location")
        submitted = st.form_submit_button("Register reserve")

    if submitted:
        if not name or not county or not location:
            st.error("Please fill in all fields.")
        else:
            forest_reserves.insert_one(
                {"name": name, "county": county, "location": location}
            )
            finish(f"{name} registered successfully!")

    st.subheader("All forest reserves")

    if not reserves:
        st.info("No forest reserves registered yet.")
    else:
        st.dataframe(
            [
                {"Name": r["name"], "County": r["county"], "Location": r["location"]}
                for r in reserves
            ],
            hide_index=True,
        )

# ---------- Tab 2: Planting records ----------
with tab_planting:
    st.subheader("Add a planting record")

    if not reserves:
        st.info("Register a forest reserve first.")
    else:
        with st.form("add_record", clear_on_submit=True, enter_to_submit=False):
            col1, col2, col3 = st.columns(3)
            reserve_index = col1.selectbox(
                "Forest reserve",
                range(len(reserves)),
                format_func=lambda i: reserves[i]["name"],
            )
            planting_date = col2.date_input("Planting date")
            trees_planted = col3.number_input(
                "Trees planted", min_value=1, step=1
            )
            submitted = st.form_submit_button("Add record")

        if submitted:
            planting_records.insert_one(
                {
                    "forest_reserve_id": reserves[reserve_index]["_id"],
                    "date": datetime.combine(planting_date, datetime.min.time()),
                    "trees_planted": trees_planted,
                }
            )
            finish("Planting record added successfully!")

    st.subheader("All planting records")

    if not records:
        st.info("No planting records yet.")
    else:
        st.dataframe(
            [
                {
                    "Forest reserve": reserve_names_by_id.get(
                        r["forest_reserve_id"], "Unknown reserve"
                    ),
                    "Date": r["date"].strftime("%Y-%m-%d"),
                    "Trees planted": r["trees_planted"],
                }
                for r in records
            ],
            hide_index=True,
        )

# ---------- Tab 3: Manage (update and delete) ----------
with tab_manage:

    # Update a forest reserve
    with st.expander("✏️ Update a forest reserve"):
        if not reserves:
            st.info("No forest reserves to update.")
        else:
            i = st.selectbox(
                "Reserve",
                range(len(reserves)),
                format_func=lambda i: reserves[i]["name"],
                key="update_reserve",
            )
            reserve = reserves[i]
            rid = str(reserve["_id"])

            col1, col2, col3 = st.columns(3)
            new_name = col1.text_input("Name", value=reserve["name"], key=f"name_{rid}")
            new_county = col2.text_input("County", value=reserve["county"], key=f"county_{rid}")
            new_location = col3.text_input("Location", value=reserve["location"], key=f"location_{rid}")

            if st.button("Update reserve"):
                if not new_name or not new_county or not new_location:
                    st.error("Please fill in all fields.")
                else:
                    forest_reserves.update_one(
                        {"_id": reserve["_id"]},
                        {"$set": {"name": new_name, "county": new_county, "location": new_location}},
                    )
                    finish("Forest reserve updated successfully!")

    # Delete a forest reserve (blocked if it still has planting records)
    with st.expander("🗑️ Delete a forest reserve"):
        if not reserves:
            st.info("No forest reserves to delete.")
        else:
            i = st.selectbox(
                "Reserve",
                range(len(reserves)),
                format_func=lambda i: reserves[i]["name"],
                key="delete_reserve",
            )
            reserve = reserves[i]
            linked = planting_records.count_documents({"forest_reserve_id": reserve["_id"]})

            if linked > 0:
                st.warning(
                    f"{reserve['name']} has {linked} planting record(s). "
                    "Delete those first."
                )
            elif st.button("Delete reserve"):
                forest_reserves.delete_one({"_id": reserve["_id"]})
                finish(f"{reserve['name']} deleted.")

    # Update a planting record
    with st.expander("✏️ Update a planting record"):
        if not records:
            st.info("No planting records to update.")
        else:
            i = st.selectbox(
                "Record",
                range(len(records)),
                format_func=lambda i: record_label(records[i]),
                key="update_record",
            )
            record = records[i]

            new_trees = st.number_input(
                "Trees planted",
                min_value=1,
                value=record["trees_planted"],
                step=1,
                key=f"trees_{record['_id']}",
            )

            if st.button("Update record"):
                planting_records.update_one(
                    {"_id": record["_id"]},
                    {"$set": {"trees_planted": new_trees}},
                )
                finish("Planting record updated successfully!")

    # Delete a planting record
    with st.expander("🗑️ Delete a planting record"):
        if not records:
            st.info("No planting records to delete.")
        else:
            i = st.selectbox(
                "Record",
                range(len(records)),
                format_func=lambda i: record_label(records[i]),
                key="delete_record",
            )

            if st.button("Delete record"):
                planting_records.delete_one({"_id": records[i]["_id"]})
                finish("Planting record deleted.")
