# 🌳 Miti Log

A simple app for **community groups, schools and volunteers** in Kenya to record the trees they plant: **where**, **when**, **how many**, and **who** organised it. Built with Python, Streamlit and MongoDB.

*"Miti" is Swahili for "trees".*

🔗 **Live app:** https://miti-log.streamlit.app/

> The live app uses test data and anyone can edit it, so please use made-up names. If it shows a connection error, the free database may be asleep.

> **My project helps community groups, schools and volunteers in Kenya keep one record of the trees they plant, because the details (where, when, how many, who) often end up scattered across notebooks and WhatsApp chats, or aren't written down at all.**

## Why it exists

Tree-planting happens all the time: school clubs, churches, youth groups and volunteers plant trees across Kenya. But the record of where, when and how many often ends up in a notebook, a WhatsApp chat, or nowhere at all. Miti Log gives a group one simple place to keep that record.

## Features

**MVP** (the core the app needs to be useful)

- **Planting sites:** register, view, edit and delete places trees are planted (a forest reserve, school compound, riverbank…) with name, county and location
- **Planting records:** add, view, edit and delete planting events: site, date, number of trees and who organised it
- **Checks before saving:** required fields, at least 1 tree, no future dates, with a clear message saying what's wrong
- **Safe deletes:** a site can't be deleted while it still has planting records
- **Totals at a glance:** planting sites, planting records, trees planted
- **Feedback on every action:** success pop-ups after adding, editing or deleting

**Stretch** (added on top)

- **Filters:** by planting site, organiser and date range, with a one-click **Clear filters**
- **CSV download** of exactly what's shown, filters included
- **Tree species** (optional) on each record
- **Edit and delete buttons on every row**, in pop-up windows
- **About page** with the problem, who it's for, how it works and how it was built

## Screenshots

*All names and numbers in the screenshots are made-up demo data.*

**Planting sites:** filters on the left, totals at the top, then register a site and manage it from the table.

![Register a planting site](screenshots/sites-form.png)

![All planting sites](screenshots/sites-table.png)

**Planting records:** add a planting event, then edit, delete or download the records.

![Add a planting record](screenshots/records-form.png)

![All planting records](screenshots/records-table.png)

## Tech stack

- **Python**: application logic
- **Streamlit**: the interface, deployed on Streamlit Community Cloud
- **MongoDB Atlas + PyMongo**: the database (the connection is cached, so it's made once, not on every click)
- **python-dotenv / Streamlit secrets**: keep the database connection string out of the code
- **csv + io** (Python's standard library): build the CSV downloads
- **unittest** (Python's standard library): tests for the record checks

## Data model

**`planting_sites`**

| Field | Type | Notes |
|---|---|---|
| `_id` | ObjectId | added by MongoDB |
| `name` | text | required |
| `county` | text | required |
| `location` | text | required |

**`planting_records`**

| Field | Type | Notes |
|---|---|---|
| `_id` | ObjectId | added by MongoDB |
| `site_id` | ObjectId | links the record to its planting site |
| `date` | date | required, can't be in the future |
| `trees_planted` | whole number | required, at least 1 |
| `organiser` | text | required |
| `species` | text | optional |

## How the code is organised

| File | What it does |
|---|---|
| `app.py` | The screens: everything you see and click. It reads the forms, shows the tables and messages, and hands the saving to the other files. |
| `planting_record.py` | The `PlantingRecord` class. `is_valid()` checks a record (organiser filled in, at least 1 tree, no future date) and returns an error message or `""`. `to_document()` gets it ready to save. |
| `database.py` | All the MongoDB code: connecting, and adding, reading, updating and deleting sites and records. |
| `test_planting_record.py` | Tests that break one rule at a time and check the right message comes back. |

In short: **the screens collect the input, the class checks it, and the database file saves it.**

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
3. Copy `.env.example` to `.env` and put in your own MongoDB connection string
   ```
   MONGO_URI=your_connection_string_here
   ```
4. Run the app
   ```bash
   streamlit run app.py
   ```
5. Run the tests
   ```bash
   python -m unittest -v
   ```

## How it was built

Miti Log started as my one-week Python project at Zindua School (September 2026), called *Kenya Forest Tracker*: one long page for recording "forest reserves" and planting records.

In December 2026 I rebuilt it with what I'd learned since: planting sites instead of only forest reserves, organisers, filters, edit and delete on every row, CSV downloads, a faster database connection and a clearer layout. I then reorganised the code into separate files, added the `PlantingRecord` class with tests, and pinned the package versions. The original one-week version is kept under the Git tag `original-v1`.

## Limitations

- The app records **trees planted, not trees that survive**. Planting a tree is not the same as growing one.
- Kenya already records planting nationally through the **JazaMiti** app. Miti Log is deliberately smaller: a simple record for one group.

## What's next

Miti Log works as a shared record, but it doesn't yet give anything back to the people using it. Research in December 2026 pointed to a more useful direction:

- **Survival, not just planting:** the real gap in Kenya's tree-growing push is knowing which trees survive.
- **Schools log the care, sponsors see the results:** companies and agencies that fund planting (often for about three years of aftercare) need proof their trees survived; schools and groups do the watering and check-ins.
- **Optional sign-in,** so each group or sponsor sees only its own sites and records.

The findings, open questions and sources are in [NEXT_STEPS.md](NEXT_STEPS.md).
