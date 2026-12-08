import unittest
from datetime import date
from bill_tracker import bill_dataframe, bill_summary, make_bill_record, upsert_bill

class BillTrackerTests(unittest.TestCase):
    def test_normalises_month_and_dates(self):
        record = make_bill_record(date(2026, 5, 19), "1234.567", 321.456, date(2026, 6, 5), True, "  high usage ")
        self.assertEqual(record["month"], "2026-05-01")
        self.assertEqual(record["amount"], 1234.57)
        self.assertEqual(record["kwh"], 321.46)
        self.assertEqual(record["notes"], "high usage")

    def test_rejects_negative_values_and_bad_dates(self):
        with self.assertRaises(ValueError): make_bill_record("2026-05-01", -1, 10)
        with self.assertRaises(ValueError): make_bill_record("2026-05-01", 1, -10)
        with self.assertRaises(ValueError): make_bill_record("not-a-date", 1, 10)

    def test_same_month_updates_instead_of_duplicating(self):
        first = make_bill_record("2026-01-20", 1000, 200)
        updated = make_bill_record("2026-01-01", 1200, 220)
        records = upsert_bill([first], updated)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["amount"], 1200.0)

    def test_summary_is_newest_based_and_calculates_change(self):
        records = upsert_bill([], make_bill_record("2026-01-01", 1000, 200))
        records = upsert_bill(records, make_bill_record("2026-02-01", 1250, 240))
        summary = bill_summary(records)
        self.assertEqual(summary["total"], 2250.0)
        self.assertEqual(summary["average"], 1125.0)
        self.assertEqual(summary["change"], 250.0)
        self.assertEqual(summary["latest"]["month"], "2026-02-01")

    def test_empty_summary_and_display_table(self):
        self.assertEqual(bill_summary([])["latest"], None)
        record = make_bill_record("2026-02-01", 1250, 240, paid=True)
        table = bill_dataframe([record])
        self.assertEqual(table.iloc[0]["Status"], "Paid")
        self.assertEqual(table.iloc[0]["Bill amount"], "J$1,250.00")

if __name__ == "__main__": unittest.main()
