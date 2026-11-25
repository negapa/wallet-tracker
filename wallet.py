import csv
import json
import math
import os


def parse_amount(text, allow_zero=False):
    try:
        value = float(text.strip().replace(",", ""))
    except ValueError:
        raise ValueError("Please enter a number, for example 250.")
    if not math.isfinite(value):
        raise ValueError("Please enter a number, for example 250.")
    if value < 0:
        raise ValueError("The amount cannot be negative.")
    if value == 0 and not allow_zero:
        raise ValueError("The amount must be greater than zero.")
    return value


class Wallet:
    def __init__(self):
        self.initial_balance = 0.0
        self.transactions = []
        self.budgets = {}

    @property
    def balance(self):
        return self.initial_balance + sum(t["amount"] for t in self.transactions)

    def add_transaction(self, kind, category, amount, when):
        # income is stored as a positive amount and an expense as a negative one
        if kind == "Income":
            self.transactions.append({"date": when.isoformat(), "category": "Income", "amount": amount})
        else:
            self.transactions.append({"date": when.isoformat(), "category": category, "amount": -amount})

    def total_income(self):
        return sum(t["amount"] for t in self.transactions if t["amount"] > 0)

    def total_expenses(self):
        return -sum(t["amount"] for t in self.transactions if t["amount"] < 0)

    def expense_totals(self):
        totals = {}
        for t in self.transactions:
            if t["amount"] < 0:
                totals[t["category"]] = totals.get(t["category"], 0) - t["amount"]
        return totals

    def save(self, path):
        data = {"initial_balance": self.initial_balance, "transactions": self.transactions,
                "budgets": self.budgets}
        temporary = str(path) + ".tmp"
        with open(temporary, "w", encoding="utf-8") as data_file:
            json.dump(data, data_file, indent=2)
        os.replace(temporary, path)  # a crash while writing cannot damage the old file

    @classmethod
    def load(cls, path):
        wallet = cls()
        try:
            with open(path, encoding="utf-8-sig") as data_file:  # also reads files saved with a BOM, as Notepad does
                data = json.load(data_file)
            wallet.initial_balance = float(data["initial_balance"])
            wallet.transactions = list(data["transactions"])
            wallet.budgets = dict(data.get("budgets", {}))
        except FileNotFoundError:
            return cls()
        except (json.JSONDecodeError, KeyError, TypeError, ValueError):
            os.replace(path, str(path) + ".broken")
            return cls()
        return wallet

    def delete_transaction(self, index):
        del self.transactions[index]

    def export_csv(self, path):
        with open(path, "w", newline="", encoding="utf-8") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(["date", "category", "amount"])
            for t in self.transactions:
                writer.writerow([t["date"], t["category"], t["amount"]])

    def monthly_totals(self):
        months = {}
        for t in self.transactions:
            month = t["date"][:7]  # "2023-09"
            income, expenses = months.get(month, (0.0, 0.0))
            if t["amount"] > 0:
                income += t["amount"]
            else:
                expenses -= t["amount"]
            months[month] = (income, expenses)
        return [(month, income, expenses) for month, (income, expenses) in sorted(months.items())]

    def set_budget(self, category, limit):
        if limit > 0:
            self.budgets[category] = limit
        else:
            self.budgets.pop(category, None)

    def month_spent(self, category, month):
        # month looks like "2023-09"
        return -sum(t["amount"] for t in self.transactions
                    if t["category"] == category and t["amount"] < 0 and t["date"][:7] == month)

    def over_budget(self, category, when):
        limit = self.budgets.get(category)
        if limit is None:
            return 0.0
        spent = self.month_spent(category, when.isoformat()[:7])
        return max(0.0, spent - limit)
