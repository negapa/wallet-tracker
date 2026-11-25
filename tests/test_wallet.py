import csv
import json
import os
import sys
import tempfile
import unittest
from datetime import date

# wallet.py is in the folder above
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from wallet import Wallet, parse_amount


class TestParseAmount(unittest.TestCase):
    def test_numbers(self):
        self.assertEqual(parse_amount("250"), 250.0)
        self.assertEqual(parse_amount(" 12.5 "), 12.5)
        self.assertEqual(parse_amount("1,500"), 1500.0)

    def test_text_is_rejected(self):
        for text in ("", "abc", "12abc", "nan", "inf"):
            with self.assertRaises(ValueError, msg=text):
                parse_amount(text)

    def test_zero_and_negative(self):
        with self.assertRaises(ValueError):
            parse_amount("0")
        with self.assertRaises(ValueError):
            parse_amount("-5")
        self.assertEqual(parse_amount("0", allow_zero=True), 0.0)


class TestWallet(unittest.TestCase):
    def setUp(self):
        self.wallet = Wallet()
        self.wallet.initial_balance = 2000
        self.day = date(2023, 9, 22)

    def test_expense_lowers_the_balance(self):
        self.wallet.add_transaction("Expense", "Food & Drinks", 300, self.day)
        self.assertEqual(self.wallet.balance, 1700)

    def test_income_raises_the_balance(self):
        self.wallet.add_transaction("Income", "Food & Drinks", 320, self.day)
        self.assertEqual(self.wallet.balance, 2320)

    def test_income_ignores_the_chosen_category(self):
        self.wallet.add_transaction("Income", "Food & Drinks", 320, self.day)
        self.assertEqual(self.wallet.transactions[0]["category"], "Income")

    def test_totals_and_expenses_by_category(self):
        # the same numbers as in the first screenshot of the original app
        for category, amount in [("Food & Drinks", 300), ("Housing", 200), ("Communication, PC", 270),
                                 ("Vehicle", 340), ("Investments", 450)]:
            self.wallet.add_transaction("Expense", category, amount, self.day)
        self.wallet.add_transaction("Income", "Income", 320, self.day)
        self.assertEqual(self.wallet.total_income(), 320)
        self.assertEqual(self.wallet.total_expenses(), 1560)
        self.assertEqual(self.wallet.balance, 760)
        self.assertEqual(self.wallet.expense_totals()["Vehicle"], 340)

    def test_same_category_adds_up(self):
        self.wallet.add_transaction("Expense", "Shopping", 100, self.day)
        self.wallet.add_transaction("Expense", "Shopping", 50, self.day)
        self.assertEqual(self.wallet.expense_totals(), {"Shopping": 150})


class TestSaveAndLoad(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.folder.name, "wallet_data.json")

    def tearDown(self):
        self.folder.cleanup()

    def test_round_trip(self):
        wallet = Wallet()
        wallet.initial_balance = 500
        wallet.add_transaction("Expense", "Housing", 200, date(2023, 9, 22))
        wallet.save(self.path)
        loaded = Wallet.load(self.path)
        self.assertEqual(loaded.initial_balance, 500)
        self.assertEqual(loaded.transactions, wallet.transactions)
        self.assertEqual(loaded.balance, 300)

    def test_missing_file_gives_an_empty_wallet(self):
        loaded = Wallet.load(self.path)
        self.assertEqual(loaded.transactions, [])
        self.assertEqual(loaded.balance, 0)

    def test_file_saved_with_a_byte_order_mark(self):
        # some editors, Notepad among them, save UTF-8 files with a BOM
        with open(self.path, "w", encoding="utf-8-sig") as bom_file:
            json.dump({"initial_balance": 10, "transactions": []}, bom_file)
        self.assertEqual(Wallet.load(self.path).initial_balance, 10)
        self.assertFalse(os.path.exists(self.path + ".broken"))

    def test_broken_file_is_kept_aside(self):
        with open(self.path, "w", encoding="utf-8") as broken:
            broken.write("{ this is not json")
        loaded = Wallet.load(self.path)
        self.assertEqual(loaded.transactions, [])
        self.assertTrue(os.path.exists(self.path + ".broken"))

    def test_wrong_shape_is_treated_as_broken(self):
        with open(self.path, "w", encoding="utf-8") as wrong:
            json.dump([1, 2, 3], wrong)
        self.assertEqual(Wallet.load(self.path).transactions, [])
        self.assertTrue(os.path.exists(self.path + ".broken"))


class TestDeleteAndExport(unittest.TestCase):
    def setUp(self):
        self.wallet = Wallet()
        self.wallet.initial_balance = 1000
        self.wallet.add_transaction("Expense", "Housing", 200, date(2023, 9, 1))
        self.wallet.add_transaction("Income", "Income", 50, date(2023, 9, 2))

    def test_delete_changes_the_balance(self):
        self.wallet.delete_transaction(0)
        self.assertEqual(len(self.wallet.transactions), 1)
        self.assertEqual(self.wallet.balance, 1050)

    def test_delete_with_a_bad_index(self):
        with self.assertRaises(IndexError):
            self.wallet.delete_transaction(5)

    def test_export_csv(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "export.csv")
            self.wallet.export_csv(path)
            with open(path, newline="", encoding="utf-8") as exported:
                rows = list(csv.reader(exported))
        self.assertEqual(rows[0], ["date", "category", "amount"])
        self.assertEqual(rows[1], ["2023-09-01", "Housing", "-200"])
        self.assertEqual(len(rows), 3)


class TestMonthlyTotals(unittest.TestCase):
    def test_no_transactions(self):
        self.assertEqual(Wallet().monthly_totals(), [])

    def test_months_are_grouped_and_sorted(self):
        wallet = Wallet()
        wallet.add_transaction("Expense", "Housing", 200, date(2023, 10, 5))
        wallet.add_transaction("Income", "Income", 500, date(2023, 9, 30))
        wallet.add_transaction("Expense", "Shopping", 40, date(2023, 9, 2))
        wallet.add_transaction("Expense", "Shopping", 10, date(2023, 9, 3))
        self.assertEqual(wallet.monthly_totals(), [
            ("2023-09", 500, 50),
            ("2023-10", 0, 200),
        ])


class TestBudgets(unittest.TestCase):
    def setUp(self):
        self.wallet = Wallet()
        self.wallet.set_budget("Food & Drinks", 100)

    def test_under_the_budget(self):
        self.wallet.add_transaction("Expense", "Food & Drinks", 80, date(2023, 9, 5))
        self.assertEqual(self.wallet.over_budget("Food & Drinks", date(2023, 9, 5)), 0)

    def test_over_the_budget(self):
        self.wallet.add_transaction("Expense", "Food & Drinks", 80, date(2023, 9, 5))
        self.wallet.add_transaction("Expense", "Food & Drinks", 50, date(2023, 9, 20))
        self.assertEqual(self.wallet.over_budget("Food & Drinks", date(2023, 9, 20)), 30)

    def test_each_month_starts_again(self):
        self.wallet.add_transaction("Expense", "Food & Drinks", 150, date(2023, 9, 5))
        self.assertEqual(self.wallet.over_budget("Food & Drinks", date(2023, 10, 1)), 0)

    def test_other_categories_do_not_count(self):
        self.wallet.add_transaction("Expense", "Shopping", 500, date(2023, 9, 5))
        self.assertEqual(self.wallet.month_spent("Food & Drinks", "2023-09"), 0)
        self.assertEqual(self.wallet.over_budget("Shopping", date(2023, 9, 5)), 0)

    def test_zero_removes_a_budget(self):
        self.wallet.set_budget("Food & Drinks", 0)
        self.assertEqual(self.wallet.budgets, {})

    def test_budgets_are_saved(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "wallet_data.json")
            self.wallet.save(path)
            self.assertEqual(Wallet.load(path).budgets, {"Food & Drinks": 100})

    def test_old_files_without_budgets_still_load(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "wallet_data.json")
            with open(path, "w", encoding="utf-8") as old_file:
                json.dump({"initial_balance": 10, "transactions": []}, old_file)
            self.assertEqual(Wallet.load(path).budgets, {})


if __name__ == '__main__':
    unittest.main()
