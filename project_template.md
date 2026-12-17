1. What is the problem you are solving?
> Businesses or your audience care about problems. Make the problem clear and relatable

Community groups, schools and volunteers organise tree-planting events, but the details (where, when, how many trees, who organised it and which species) can end up scattered across notebooks and spreadsheets. Miti Log (formerly Kenya Forest Tracker) keeps these records in one place.

Looking back: Kenya now records planting nationally through the JazaMiti app. The bigger open problem is knowing how many planted trees actually survive, which this app does not track.

2. What tools did you use?
> Python? GeoPanadas? Google Big Query?
> Tell your audience how you got the answer,  tools show your capability
> Dive deep in this in your technical article

- **Python**: application logic
- **Streamlit**: web interface (sections, forms, edit/delete pop-ups, sidebar filters, CSV downloads, custom dark theme), deployed on Streamlit Community Cloud
- **MongoDB Atlas + PyMongo**: database with two linked collections (planting sites and planting records)
- **python-dotenv / Streamlit secrets**: keep the database password out of the code

3. What insights did you or do you want to discover?/ What Solutions do you want to offer? Do People even need these solutions?
> Don’t just say “dashboard done.”
> Share the “aha!” moments, they matter more that the visuals

- Aha moment: **planting a tree is not the same as growing one.** The app counts trees planted, not trees that survive.
- I chose the problem without speaking to forest managers. Researching it later showed a national app already covers planting records, so a real problem has to be validated with users before building.
- Deciding who the app is for changed the design: once the users were community groups rather than forest managers, "forest reserves" became "planting sites", and each record gained an organiser.
- Future questions the data could answer: how many trees each site plants over time, which groups plant most, and which species get planted.

4. How would a business or a community (for Social Impact Projects) benefit from your work?
> Be specific. Think money saved, process improves, better decisions made
> That’s your **real value**

- **Organised records**: planting events are stored in one place instead of paper notes.
- **Accountability**: each record shows where, when, how many trees and who organised it.
- **Easy to share**: filters and CSV downloads let a group pull out its own records and open them in Excel.
- **Safer data**: a site can't be deleted while it still has planting records, so history isn't lost by accident.
- **Honest limit**: real impact would need survival checks after planting, which is the next problem worth solving.
