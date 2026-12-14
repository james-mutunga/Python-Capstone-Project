# Kenya Forest Tracker

A simple web app for recording tree-planting activities at Kenyan forest reserves, built with Python, Streamlit and MongoDB.

🔗 **Live demo:** https://kenya-forest-tracker.streamlit.app/

> The demo uses test data and anyone can edit it. If it shows a connection error, the free database may be asleep.

Built in one week as the end-of-module project for the Python module at Zindua School (Sep 2026).

## Features

- Register forest reserves (name, county, location)
- Add planting records (reserve, date, number of trees)
- View all reserves and planting records
- Update reserve details, and the number of trees in a record
- Delete planting records and reserves (a reserve can't be deleted while it still has planting records)
- Tabs, tables and a dark green theme for easy navigation

## Tech stack

- **Python**: application logic
- **Streamlit**: web interface
- **MongoDB Atlas + PyMongo**: database
- **python-dotenv**: keeps the database connection string out of the code

## Data model

| Collection | Fields |
|---|---|
| `forest_reserves` | name, county, location |
| `planting_records` | forest_reserve_id, date, trees_planted |

Each planting record links to its reserve through the reserve's MongoDB ID.

## Getting started

1. Clone the repo
   ```bash
   git clone https://github.com/james-mutunga/Python-Capstone-Project.git
   cd Python-Capstone-Project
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

## Limitations and what I learned

- The app records **trees planted, not trees that survive**. Planting a tree is not the same as growing one.
- Kenya already records planting nationally through the **JazaMiti** app, so the bigger open problem is tracking survival after planting.
- Planting record updates only change the tree count. Dates can't be edited.
- I chose the problem without speaking to forest managers. Next time I'd validate the problem with real users before building.
