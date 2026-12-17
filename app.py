# Kenya Forest Tracker
# A simple app for community groups, schools and volunteers to record the trees they plant.

# PLANTING SITE: ID, NAME, COUNTY, LOCATION (e.g. a forest reserve, school compound or riverbank)
# PLANTING RECORD: ID, SITE, DATE, NUMBER OF TREES PLANTED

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
planting_sites = db["planting_sites"]
planting_records = db["planting_records"]


def finish(message):
    """Remember a success message, then reload the page so tables show the change."""
    st.session_state["flash"] = message
    st.rerun()


# Load the data once per page load
sites = list(planting_sites.find())
records = list(planting_records.find())
site_names_by_id = {site["_id"]: site["name"] for site in sites}

# Sidebar: filter what the numbers and tables show
st.sidebar.header("Filters")
all_counties = sorted({r["county"] for r in sites})
chosen_counties = st.sidebar.multiselect("County", all_counties, placeholder="All counties")

if chosen_counties:
    shown_sites = [r for r in sites if r["county"] in chosen_counties]
    shown_ids = {r["_id"] for r in shown_sites}
    shown_records = [r for r in records if r["site_id"] in shown_ids]
else:
    shown_sites = sites
    shown_records = records


def record_label(record):
    """A readable name for a planting record, e.g. 'Karura — 2026-09-20 — 50 trees'."""
    site_name = site_names_by_id.get(record["site_id"], "Unknown site")
    return f"{site_name} — {record['date'].strftime('%Y-%m-%d')} — {record['trees_planted']} trees"


# Header
st.title("🌳 Kenya Forest Tracker")
st.caption("Record tree-planting in Kenya: where, when, and how many trees.")
st.markdown("For **community groups, schools and volunteers** who organise tree-planting and want a simple record of it.")

with st.expander("ℹ️ How it works"):
    st.markdown(
        "1. **Register** a planting site (name, county, location), e.g. a forest reserve, school compound or riverbank\n"
        "2. **Add** a planting record: pick the site, the date and the number of trees\n"
        "3. **See** the totals at the top, and every record in the tables\n"
        "4. **Fix or remove** records in the Manage tab"
    )

# Show the message saved by finish(), once
if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))

# Number row: the big picture at a glance
col1, col2, col3 = st.columns(3)
col1.metric("Planting sites", len(shown_sites))
col2.metric("Planting records", len(shown_records))
col3.metric("Trees planted", f"{sum(r['trees_planted'] for r in shown_records):,}")

tab_sites, tab_planting, tab_manage = st.tabs(
    ["📍 Planting Sites", "🌱 Planting Records", "⚙️ Manage"]
)

# ---------- Tab 1: Planting sites ----------
with tab_sites:
    st.subheader("Register a planting site")
    st.caption("Add each site once: a forest reserve, a school compound, a riverbank. You'll pick it from a list when recording plantings.")

    with st.form("register_site", clear_on_submit=True, enter_to_submit=False):
        col1, col2, col3 = st.columns(3)
        name = col1.text_input("Name")
        county = col2.text_input("County")
        location = col3.text_input("Location")
        submitted = st.form_submit_button("Register site")

    if submitted:
        if not name or not county or not location:
            st.error("Please fill in all fields.")
        else:
            planting_sites.insert_one(
                {"name": name, "county": county, "location": location}
            )
            finish(f"{name} registered successfully!")

    st.subheader("All planting sites")
    st.caption("Every registered site. Use the County filter on the left to narrow it down.")

    if not shown_sites:
        st.info("No planting sites to show.")
    else:
        st.dataframe(
            [
                {"Name": r["name"], "County": r["county"], "Location": r["location"]}
                for r in shown_sites
            ],
            hide_index=True,
        )

# ---------- Tab 2: Planting records ----------
with tab_planting:
    st.subheader("Add a planting record")
    st.caption("Log one planting event: which site, when, and how many trees.")

    if not sites:
        st.info("Register a planting site first.")
    else:
        with st.form("add_record", clear_on_submit=True, enter_to_submit=False):
            col1, col2, col3 = st.columns(3)
            site_index = col1.selectbox(
                "Planting site",
                range(len(sites)),
                format_func=lambda i: sites[i]["name"],
            )
            planting_date = col2.date_input("Planting date")
            trees_planted = col3.number_input(
                "Trees planted", min_value=1, step=1
            )
            submitted = st.form_submit_button("Add record")

        if submitted:
            planting_records.insert_one(
                {
                    "site_id": sites[site_index]["_id"],
                    "date": datetime.combine(planting_date, datetime.min.time()),
                    "trees_planted": trees_planted,
                }
            )
            finish("Planting record added successfully!")

    st.subheader("All planting records")
    st.caption("Every planting event recorded so far, filtered by the County filter on the left.")

    if not shown_records:
        st.info("No planting records to show.")
    else:
        st.dataframe(
            [
                {
                    "Site": site_names_by_id.get(
                        r["site_id"], "Unknown site"
                    ),
                    "Date": r["date"].strftime("%Y-%m-%d"),
                    "Trees planted": r["trees_planted"],
                }
                for r in shown_records
            ],
            hide_index=True,
        )

# ---------- Tab 3: Manage (update and delete) ----------
with tab_manage:
    st.caption("Fix mistakes or remove entries. A site can only be deleted once its planting records are gone.")

    # Update a planting site
    with st.expander("✏️ Update a planting site"):
        if not sites:
            st.info("No planting sites to update.")
        else:
            i = st.selectbox(
                "Site",
                range(len(sites)),
                format_func=lambda i: sites[i]["name"],
                key="update_site",
            )
            site = sites[i]
            rid = str(site["_id"])

            col1, col2, col3 = st.columns(3)
            new_name = col1.text_input("Name", value=site["name"], key=f"name_{rid}")
            new_county = col2.text_input("County", value=site["county"], key=f"county_{rid}")
            new_location = col3.text_input("Location", value=site["location"], key=f"location_{rid}")

            if st.button("Update site"):
                if not new_name or not new_county or not new_location:
                    st.error("Please fill in all fields.")
                else:
                    planting_sites.update_one(
                        {"_id": site["_id"]},
                        {"$set": {"name": new_name, "county": new_county, "location": new_location}},
                    )
                    finish("Planting site updated successfully!")

    # Delete a planting site (blocked if it still has planting records)
    with st.expander("🗑️ Delete a planting site"):
        if not sites:
            st.info("No planting sites to delete.")
        else:
            i = st.selectbox(
                "Site",
                range(len(sites)),
                format_func=lambda i: sites[i]["name"],
                key="delete_site",
            )
            site = sites[i]
            linked = planting_records.count_documents({"site_id": site["_id"]})

            if linked > 0:
                st.warning(
                    f"{site['name']} has {linked} planting record(s). "
                    "Delete those first."
                )
            elif st.button("Delete site"):
                planting_sites.delete_one({"_id": site["_id"]})
                finish(f"{site['name']} deleted.")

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
