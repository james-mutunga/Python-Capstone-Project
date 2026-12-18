# Miti Log (formerly Kenya Forest Tracker)
# A simple app for community groups, schools and volunteers to record the trees they plant.

# PLANTING SITE: ID, NAME, COUNTY, LOCATION (e.g. a forest reserve, school compound or riverbank)
# PLANTING RECORD: ID, SITE, DATE, NUMBER OF TREES PLANTED, ORGANISED BY, TREE SPECIES (optional)

import csv
import io
import os
import streamlit as st
from pymongo import MongoClient
from dotenv import load_dotenv
from datetime import datetime

# Page settings (must be the first Streamlit command)
st.set_page_config(page_title="Miti Log", page_icon="🌳")

# Page styling:
# - success pop-ups (toasts): dark green box, light text, bright green edge on the left
# - table rows: a thin line between rows
st.markdown(
    """
    <style>
    [data-testid="stToast"] {
        background-color: #14261A !important;
        border: 1px solid #2E7D32 !important;
        border-left: 4px solid #66BB6A !important;
    }
    [data-testid="stToast"] * {
        color: #E8F5E9 !important;
        font-weight: 400 !important;
    }
    hr.row-line {
        margin: 0;
        border: none;
        border-top: 1px solid rgba(255, 255, 255, 0.08);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Load environment variables
load_dotenv()

# Get MongoDB connection string
mongo_uri = os.environ.get("MONGO_URI")

if not mongo_uri:
    st.error("MONGO_URI is not set.")
    st.stop()

# Connect to MongoDB once, and reuse the same connection on every click
@st.cache_resource
def get_client(uri):
    client = MongoClient(uri, serverSelectionTimeoutMS=5000)
    client.admin.command("ping")  # fail early if the database can't be reached
    return client


try:
    client = get_client(mongo_uri)
except Exception as e:
    st.error(f"MongoDB connection failed: {e}")
    st.stop()

db = client["kenya_forest_tracker"]
planting_sites = db["planting_sites"]
planting_records = db["planting_records"]


def finish(message, where="top"):
    """Remember a success message and where to show it, then reload the page so tables show the change."""
    st.session_state["flash"] = {"text": message, "where": where}
    st.rerun()


def reset_form(name):
    """Give a form a fresh key next time, so it comes back empty after a successful save."""
    st.session_state[f"{name}_version"] = st.session_state.get(f"{name}_version", 0) + 1


def form_key(name):
    """The form's current key, e.g. 'add_record_0', then 'add_record_1' after a reset."""
    return f"{name}_{st.session_state.get(f'{name}_version', 0)}"


def to_csv(rows):
    """Turn a list of dictionaries (one per row) into CSV text for downloading."""
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue()


def show_flash(where):
    """Show the saved success message once, as a pop-up that fades after 5 seconds."""
    flash = st.session_state.get("flash")
    if flash and flash["where"] == where:
        # A pop-up in the corner that disappears by itself after 5 seconds
        st.toast(flash["text"], icon=":material/check_circle:", duration=5)
        del st.session_state["flash"]


# Load the data once per page load
sites = list(planting_sites.find())
records = list(planting_records.find())
site_names_by_id = {site["_id"]: site["name"] for site in sites}

# Sidebar: filter what the numbers and tables show
st.sidebar.header("Filters")


def clear_filters():
    """Forget the chosen filters, so every widget goes back to its default (show everything)."""
    for key in ["filter_sites", "filter_organisers", "filter_use_dates", "filter_dates"]:
        st.session_state.pop(key, None)


st.sidebar.button("Clear filters", on_click=clear_filters)

chosen_site_idx = st.sidebar.multiselect(
    "Planting site",
    list(range(len(sites))),
    format_func=lambda i: sites[i]["name"],
    placeholder="All sites",
    key="filter_sites",
)
organisers = sorted({r.get("organiser", "Not recorded") for r in records})
chosen_organisers = st.sidebar.multiselect(
    "Organised by", organisers, placeholder="All organisers", key="filter_organisers"
)

date_range = None
if records:
    # The date filter is opt-in: it only applies while the box is ticked
    if st.sidebar.checkbox("Filter by date", key="filter_use_dates"):
        first_date = min(r["date"].date() for r in records)
        last_date = max(r["date"].date() for r in records)
        picked = st.sidebar.date_input(
            "Date range",
            value=(first_date, last_date),
            format="YYYY-MM-DD",
            help="Type the dates (YYYY-MM-DD) or pick them from the calendar.",
            key="filter_dates",
        )
        # While picking, Streamlit can return just one date; only filter once both are chosen
        if isinstance(picked, (list, tuple)) and len(picked) == 2:
            date_range = picked

# Keep only the records that match every chosen filter
shown_records = records
if chosen_site_idx:
    chosen_ids = {sites[i]["_id"] for i in chosen_site_idx}
    shown_records = [r for r in shown_records if r["site_id"] in chosen_ids]
if chosen_organisers:
    shown_records = [r for r in shown_records if r.get("organiser", "Not recorded") in chosen_organisers]
if date_range:
    start, end = date_range
    shown_records = [r for r in shown_records if start <= r["date"].date() <= end]

# With no filters, show every site; with filters, only sites that appear in the matching records
filters_on = bool(chosen_site_idx or chosen_organisers or date_range)
if filters_on:
    ids_in_records = {r["site_id"] for r in shown_records}
    shown_sites = [s for s in sites if s["_id"] in ids_in_records]
else:
    shown_sites = sites


def record_label(record):
    """A readable name for a planting record, e.g. 'Karura — 2026-09-20 — 50 trees'."""
    site_name = site_names_by_id.get(record["site_id"], "Unknown site")
    organiser = record.get("organiser", "Not recorded")
    return f"{site_name} — {record['date'].strftime('%Y-%m-%d')} — {record['trees_planted']} trees — {organiser}"


@st.dialog("Edit planting site")
def edit_site_dialog(site):
    """A pop-up form to edit one site."""
    with st.form(f"edit_site_{site['_id']}", enter_to_submit=False):
        new_name = st.text_input("Name *", value=site["name"])
        new_county = st.text_input("County *", value=site["county"])
        new_location = st.text_input("Location *", value=site["location"])
        st.caption("All fields marked * are required.")
        saved = st.form_submit_button("Save changes", type="primary")

    if saved:
        if not new_name.strip() or not new_county.strip() or not new_location.strip():
            st.error("Please fill in all required fields (marked *).")
        else:
            planting_sites.update_one(
                {"_id": site["_id"]},
                {"$set": {"name": new_name.strip(), "county": new_county.strip(), "location": new_location.strip()}},
            )
            finish(f"{new_name.strip()} updated successfully!")


@st.dialog("Delete planting site")
def delete_site_dialog(site):
    """A pop-up that confirms before deleting one site (blocked if it still has planting records)."""
    linked = planting_records.count_documents({"site_id": site["_id"]})
    if linked > 0:
        st.warning(
            f"**{site['name']}** has {linked} planting record(s). "
            "Delete those (or move them to another site) first."
        )
        return

    st.write(f"Delete **{site['name']}**? This can't be undone.")
    col1, col2 = st.columns(2)
    if col1.button("Yes, delete", type="primary"):
        planting_sites.delete_one({"_id": site["_id"]})
        finish(f"{site['name']} deleted.")
    if col2.button("Cancel"):
        st.rerun()


@st.dialog("Edit planting record")
def edit_record_dialog(record):
    """A pop-up form to edit one planting record (site, date, trees, organiser)."""
    site_ids = [s["_id"] for s in sites]
    current = site_ids.index(record["site_id"]) if record["site_id"] in site_ids else 0

    with st.form(f"edit_record_{record['_id']}", enter_to_submit=False):
        new_site_index = st.selectbox(
            "Planting site *",
            range(len(sites)),
            index=current,
            format_func=lambda k: sites[k]["name"],
        )
        new_date = st.date_input(
            "Planting date *",
            value=record["date"].date(),
            format="YYYY-MM-DD",
            help="Type the date (YYYY-MM-DD) or pick it from the calendar.",
        )
        new_trees = st.number_input("Trees planted *", min_value=1, value=record["trees_planted"], step=1)
        new_organiser = st.text_input("Organised by *", value=record.get("organiser", ""))
        new_species = st.text_input("Tree species (optional)", value=record.get("species", ""))
        st.caption("All fields marked * are required.")
        saved = st.form_submit_button("Save changes", type="primary")

    if saved:
        if not new_organiser.strip():
            st.error("Please fill in all required fields (marked *).")
        else:
            planting_records.update_one(
                {"_id": record["_id"]},
                {
                    "$set": {
                        "site_id": sites[new_site_index]["_id"],
                        "date": datetime.combine(new_date, datetime.min.time()),
                        "trees_planted": new_trees,
                        "organiser": new_organiser.strip(),
                        "species": new_species.strip(),
                    }
                },
            )
            finish("Planting record updated successfully!")


@st.dialog("Delete planting record")
def delete_record_dialog(record):
    """A pop-up that confirms before deleting one planting record."""
    st.write(f"Delete this record? This can't be undone.\n\n**{record_label(record)}**")
    col1, col2 = st.columns(2)
    if col1.button("Yes, delete", type="primary"):
        planting_records.delete_one({"_id": record["_id"]})
        finish("Planting record deleted.")
    if col2.button("Cancel"):
        st.rerun()


# Header
st.title("🌳 Miti Log")
st.caption("Record tree-planting in Kenya: where, when, and how many trees.")
st.markdown("For **community groups, schools and volunteers** who organise tree-planting and want a simple record of it.")

# Show the message saved by finish(), once
show_flash("top")

# Number row: the big picture at a glance
col1, col2, col3 = st.columns(3)
col1.metric("Planting sites", len(shown_sites))
col2.metric("Planting records", len(shown_records))
col3.metric("Trees planted", f"{sum(r['trees_planted'] for r in shown_records):,}")

# Section switcher: the app remembers which section you're on, so a reload can't jump you back
SECTIONS = ["📍 Planting Sites", "🌱 Planting Records", "ℹ️ About"]
section = st.segmented_control("Section", SECTIONS, default=SECTIONS[0], key="section", label_visibility="collapsed")
if section is None:  # clicking the selected button again un-selects it; fall back to the first section
    section = SECTIONS[0]

# ---------- Tab 1: Planting sites ----------
if section == "📍 Planting Sites":
    st.subheader("Register a planting site")
    st.caption("Add each site once: a forest reserve, a school compound, a riverbank. You'll pick it from a list when recording plantings.")

    with st.form(form_key("register_site"), enter_to_submit=False):
        col1, col2, col3 = st.columns(3)
        name = col1.text_input("Name *")
        county = col2.text_input("County *")
        location = col3.text_input("Location *")
        st.caption("All fields marked * are required.")
        submitted = st.form_submit_button("Register site")

    if submitted:
        if not name or not county or not location:
            st.error("Please fill in all required fields (marked *).")
        else:
            planting_sites.insert_one(
                {"name": name, "county": county, "location": location}
            )
            reset_form("register_site")
            finish(f"{name} registered successfully!", where="register")

    show_flash("register")

    st.subheader("All planting sites")
    st.caption("Every registered site. Use :material/edit: to edit a site or :material/delete: to delete it. Use the filters on the left to narrow the list down.")

    if filters_on:
        st.caption("🔎 Filters are on: showing only sites with matching planting records. New sites appear once filters are cleared.")

    if not shown_sites:
        st.info("No planting sites to show.")
    else:
        # One row per site, with edit and delete buttons at the end
        widths = [3, 2, 3, 1, 1]
        table = st.container(border=True)  # a box around the whole table
        header = table.columns(widths)
        for col, label in zip(header, ["**Name**", "**County**", "**Location**", "", ""]):
            col.markdown(label)

        for s in shown_sites:
            table.markdown('<hr class="row-line">', unsafe_allow_html=True)  # line between rows
            row = table.columns(widths, vertical_alignment="center")
            row[0].write(s["name"])
            row[1].write(s["county"])
            row[2].write(s["location"])
            if row[3].button("", icon=":material/edit:", key=f"edit_{s['_id']}", help="Edit this site"):
                edit_site_dialog(s)
            if row[4].button("", icon=":material/delete:", key=f"delete_{s['_id']}", help="Delete this site"):
                delete_site_dialog(s)

        # Download exactly what's shown (filters included) as a CSV file
        site_rows = [{"Name": s["name"], "County": s["county"], "Location": s["location"]} for s in shown_sites]
        st.download_button(
            "⬇️ Download CSV",
            data=to_csv(site_rows),
            file_name="planting_sites.csv",
            mime="text/csv",
            on_click="ignore",
            key="download_sites",
        )

# ---------- Tab 2: Planting records ----------
if section == "🌱 Planting Records":
    st.subheader("Add a planting record")
    st.caption("Log one planting event: which site, when, how many trees, and who organised it.")

    if not sites:
        st.info("Register a planting site first.")
    else:
        with st.form(form_key("add_record"), enter_to_submit=False):
            organiser = st.text_input(
                "Organised by *", placeholder="e.g. Greenview Primary Environment Club"
            )
            col1, col2, col3 = st.columns(3)
            site_index = col1.selectbox(
                "Planting site *",
                range(len(sites)),
                format_func=lambda i: sites[i]["name"],
            )
            planting_date = col2.date_input(
                "Planting date *",
                format="YYYY-MM-DD",
                help="Type the date (YYYY-MM-DD) or pick it from the calendar.",
            )
            trees_planted = col3.number_input(
                "Trees planted *", min_value=1, step=1
            )
            species = st.text_input(
                "Tree species (optional)", placeholder="e.g. Mukinduri, Grevillea, Mango"
            )
            st.caption(
                "All fields marked * are required. "
                "Tip: you can type the planting date (e.g. 2025-03-15) instead of using the calendar."
            )
            submitted = st.form_submit_button("Add record")

        if submitted:
            if not organiser.strip():
                st.error("Please fill in all required fields (marked *).")
            else:
                planting_records.insert_one(
                    {
                        "site_id": sites[site_index]["_id"],
                        "date": datetime.combine(planting_date, datetime.min.time()),
                        "trees_planted": trees_planted,
                        "organiser": organiser.strip(),
                        "species": species.strip(),
                    }
                )
                reset_form("add_record")
                finish("Planting record added successfully!", where="add_record")

        show_flash("add_record")

    st.subheader("All planting records")
    st.caption("Every planting event recorded so far. Use :material/edit: to edit a record or :material/delete: to delete it. Use the filters on the left to narrow the list down.")

    if not shown_records:
        st.info("No planting records to show.")
    else:
        # One row per record, with edit and delete buttons at the end
        widths = [3, 2, 1.5, 3, 2.5, 1, 1]
        table = st.container(border=True)  # a box around the whole table
        header = table.columns(widths)
        for col, label in zip(header, ["**Site**", "**Date**", "**Trees**", "**Organised by**", "**Species**", "", ""]):
            col.markdown(label)

        for r in shown_records:
            table.markdown('<hr class="row-line">', unsafe_allow_html=True)  # line between rows
            row = table.columns(widths, vertical_alignment="center")
            row[0].write(site_names_by_id.get(r["site_id"], "Unknown site"))
            row[1].write(r["date"].strftime("%Y-%m-%d"))
            row[2].write(f"{r['trees_planted']:,}")
            row[3].write(r.get("organiser", "Not recorded"))
            row[4].write(r.get("species") or "Not recorded")
            if row[5].button("", icon=":material/edit:", key=f"edit_record_btn_{r['_id']}", help="Edit this record"):
                edit_record_dialog(r)
            if row[6].button("", icon=":material/delete:", key=f"delete_record_btn_{r['_id']}", help="Delete this record"):
                delete_record_dialog(r)

        # Download exactly what's shown (filters included) as a CSV file
        record_rows = [
            {
                "Site": site_names_by_id.get(r["site_id"], "Unknown site"),
                "Date": r["date"].strftime("%Y-%m-%d"),
                "Trees planted": r["trees_planted"],
                "Organised by": r.get("organiser", "Not recorded"),
                "Tree species": r.get("species") or "Not recorded",
            }
            for r in shown_records
        ]
        st.download_button(
            "⬇️ Download CSV",
            data=to_csv(record_rows),
            file_name="planting_records.csv",
            mime="text/csv",
            on_click="ignore",
            key="download_records",
        )


# ---------- About: what the app is, who it's for, and how it was built ----------
if section == "ℹ️ About":
    st.header("The problem")
    st.write(
        "Tree-planting happens all the time: school clubs, churches, youth groups and volunteers "
        "plant trees across Kenya. But the record of **where**, **when** and **how many** often ends up "
        "in a notebook, a WhatsApp chat, or nowhere at all. Without a record, it's hard for a group to "
        "show what it has done or plan what comes next."
    )

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Who it's for")
        st.markdown(
            "- **Community groups** running planting days\n"
            "- **Schools and church clubs** planting on their grounds\n"
            "- **Volunteers** who want a simple, shared record"
        )
    with col2:
        st.subheader("Objectives")
        st.markdown(
            "1. Keep **one simple record** of every planting\n"
            "2. See **totals at a glance**: sites, plantings, trees\n"
            "3. **Filter** by organiser, site or date\n"
            "4. **Download** the data as CSV for reports"
        )

    st.header("How it works")
    st.markdown(
        "1. **Register** a planting site (name, county, location), e.g. a forest reserve, school compound or riverbank\n"
        "2. **Add** a planting record: the site, the date, the number of trees, who organised it and (optionally) the tree species\n"
        "3. **See** the totals at the top, and every record in the lists\n"
        "4. **Fix or remove** anything with :material/edit: (edit) and :material/delete: (delete) on each row"
    )

    st.header("Behind the app")
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Tools")
        st.markdown(
            "- **Python**: the app's logic\n"
            "- **Streamlit**: the screens, deployed on Streamlit Community Cloud\n"
            "- **MongoDB Atlas + PyMongo**: the database\n"
            "- **python-dotenv / Streamlit secrets**: keeps the database password out of the code"
        )
    with col2:
        st.subheader("Data model")
        st.markdown(
            "| Collection | Fields |\n"
            "|---|---|\n"
            "| `planting_sites` | name, county, location |\n"
            "| `planting_records` | site_id, date, trees_planted, organiser, species |\n\n"
            "Each planting record links to its site through the site's ID."
        )
    st.markdown("📂 Code on GitHub: [james-mutunga/miti-log](https://github.com/james-mutunga/miti-log)")
