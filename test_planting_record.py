"""Tests for the PlantingRecord class. Run them with: python -m unittest"""

import unittest
from datetime import date, datetime, timedelta

from planting_record import PlantingRecord


def make_record(**changes):
    """A valid test record; pass changes to break one field at a time."""
    values = {
        "site_id": "site-1",
        "planting_date": date(2026, 3, 15),
        "trees_planted": 50,
        "organiser": "Greenview Environment Club",
        "species": "Grevillea",
    }
    values.update(changes)
    return PlantingRecord(**values)


class TestIsValid(unittest.TestCase):
    def test_good_record_passes(self):
        self.assertEqual(make_record().is_valid(), "")

    def test_missing_organiser(self):
        record = make_record(organiser="   ")
        self.assertEqual(record.is_valid(), "Please enter who organised the planting.")

    def test_zero_trees(self):
        record = make_record(trees_planted=0)
        self.assertEqual(record.is_valid(), "Trees planted must be at least 1.")

    def test_trees_not_a_whole_number(self):
        record = make_record(trees_planted=2.5)
        self.assertEqual(record.is_valid(), "Trees planted must be a whole number.")

    def test_future_date(self):
        record = make_record(planting_date=date.today() + timedelta(days=1))
        self.assertEqual(record.is_valid(), "The planting date can't be in the future.")

    def test_today_is_allowed(self):
        self.assertEqual(make_record(planting_date=date.today()).is_valid(), "")


class TestToDocument(unittest.TestCase):
    def test_document_is_ready_for_mongodb(self):
        record = make_record(organiser="  Greenview Environment Club ", species=" Grevillea ")
        document = record.to_document()
        self.assertEqual(document["date"], datetime(2026, 3, 15))
        self.assertEqual(document["organiser"], "Greenview Environment Club")
        self.assertEqual(document["species"], "Grevillea")
        self.assertEqual(document["trees_planted"], 50)


if __name__ == "__main__":
    unittest.main()
