"""The PlantingRecord class: one tree-planting event."""

from datetime import date, datetime


class PlantingRecord:
    """One planting event: which site, when, how many trees, and who organised it."""

    def __init__(self, site_id, planting_date, trees_planted, organiser, species=""):
        self.site_id = site_id
        self.planting_date = planting_date
        self.trees_planted = trees_planted
        self.organiser = organiser
        self.species = species

    def is_valid(self):
        """Return an error message, or an empty string if everything is fine."""
        if self.organiser.strip() == "":
            return "Please enter who organised the planting."
        # bool is a kind of int in Python, so rule it out on purpose
        if isinstance(self.trees_planted, bool) or not isinstance(self.trees_planted, int):
            return "Trees planted must be a whole number."
        if self.trees_planted < 1:
            return "Trees planted must be at least 1."
        if self.planting_date > date.today():
            return "The planting date can't be in the future."
        return ""

    def to_document(self):
        """Turn the record into the dictionary that MongoDB saves."""
        return {
            "site_id": self.site_id,
            # MongoDB stores full date-times, so add midnight to the date
            "date": datetime.combine(self.planting_date, datetime.min.time()),
            "trees_planted": self.trees_planted,
            "organiser": self.organiser.strip(),
            "species": self.species.strip(),
        }
