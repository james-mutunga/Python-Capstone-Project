# 🌳 Miti Log

A simple app for **community groups, schools and volunteers** in Kenya to record the trees they plant: **where**, **when**, **how many**, and **who** organised it. Built with Python, Streamlit and MongoDB.

*"Miti" is Swahili for "trees".*

🔗 **Live app:** https://miti-log.streamlit.app/

> The live app uses test data and anyone can edit it, so please use made-up names. If it shows a connection error, the free database may be asleep.

## Why it exists

Tree-planting happens all the time: school clubs, churches, youth groups and volunteers plant trees across Kenya. But the record of where, when and how many often ends up in a notebook, a WhatsApp chat, or nowhere at all. Miti Log gives a group one simple place to keep that record.

## Features

- **Planting sites:** register any place trees are planted (a forest reserve, school compound, riverbank…) with name, county and location
- **Planting records:** site, date, number of trees, who organised it, and (optionally) the tree species
- **Edit and delete buttons on every row**, in pop-up windows (a site can't be deleted while it still has planting records)
- **Totals at a glance:** planting sites, planting records, trees planted
- **Filters:** by planting site, organiser and date range, with a one-click **Clear filters**
- **CSV download** of exactly what's shown, filters included
- **About page** with the problem, who it's for, how it works and how it was built
- Required fields marked with \*, clear error messages, and success pop-ups

## Tech stack

- **Python**: application logic
- **Streamlit**: the interface, deployed on Streamlit Community Cloud
- **MongoDB Atlas + PyMongo**: the database (the connection is cached, so it's made once, not on every click)
- **python-dotenv / Streamlit secrets**: keep the database connection string out of the code
- **csv + io** (Python's standard library): build the CSV downloads

## Data model

| Collection | Fields |
|---|---|
| `planting_sites` | name, county, location |
| `planting_records` | site_id, date, trees_planted, organiser, species |

Each planting record links to its site through the site's MongoDB ID.

## Getting started

1. Clone the repo
   ```bash
   git clone https://github.com/james-mutunga/miti-log.git
   cd miti-log
   ```
2. Create a virtual environment and install dependencies
   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   pip install -r requirements.txt
   ```
3. Create a `.env` file with your MongoDB connection string
   ```
   MONGO_URI=your_connection_string_here
   ```
4. Run the app
   ```bash
   streamlit run app.py
   ```

## How it was built

Miti Log started as my one-week Python project at Zindua School (September 2026), called *Kenya Forest Tracker*: one long page for recording "forest reserves" and planting records.

In December 2026 I rebuilt it with what I'd learned since: planting sites instead of only forest reserves, organisers, filters, edit and delete on every row, CSV downloads, a faster database connection and a clearer layout. The original one-week version is kept under the Git tag `original-v1`.

## Limitations

- The app records **trees planted, not trees that survive**. Planting a tree is not the same as growing one.
- Kenya already records planting nationally through the **JazaMiti** app. Miti Log is deliberately smaller: a simple record for one group.

## What's next

Miti Log works as a shared record, but it doesn't yet give anything back to the people using it. Research in December 2026 pointed to a more useful direction:

- **Survival, not just planting:** the real gap in Kenya's tree-growing push is knowing which trees survive.
- **Schools log the care, sponsors see the results:** companies and agencies that fund planting (often for about three years of aftercare) need proof their trees survived; schools and groups do the watering and check-ins.
- **Optional sign-in,** so each group or sponsor sees only its own sites and records.

The findings, open questions and sources are in [NEXT_STEPS.md](NEXT_STEPS.md).
