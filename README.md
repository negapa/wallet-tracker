# Wallet Tracker

A small desktop app for keeping track of your money, written in Python with Tkinter. You enter a starting balance, add
income and expense transactions with a category and a date, and the app shows your balance, a pie chart of your spending
by category, and your income against your expenses for each month. Amounts are in IRR. Everything is saved to a file, so it
is still there the next time you open the app.

![The main window](docs/window.png)

## What it can do
- Add income and expenses, and pick the date from a calendar
- Delete a transaction, or export all of them to a CSV file
- Show a pie chart of expenses by category, with the totals
- Show income and expenses for each month
- Set a monthly budget for a category and get a warning when you go over it

## Running it
You need Python 3.

```
pip install -r requirements.txt
python wallet_tracker.py
```

On Windows you can also download `WalletTracker.exe` from the Releases page of this repository. It needs nothing installed.

The data is saved in `wallet_data.json`, next to `wallet_tracker.py` (or next to the .exe). Delete that file to start again
from zero.

## Charts
The pictures use sample data.

![Expenses by category](docs/summary.png)

![Income and expenses per month](docs/monthly.png)

## Tests
The money logic is in `wallet.py` and has unit tests. The window code is not tested.

```
python -m unittest discover -s tests
```

## Versions
Each version is also a git tag (`v1.0` to `v3.0`). The latest one is in the main folder and the earlier ones are kept in
`earlier-versions/`. Each of them runs the same way as the latest, from inside its own folder.

| Version | Where | What it is |
|---|---|---|
| v1.0 | `earlier-versions/v1.0_original` | The original app, unchanged. |
| v1.1 | `earlier-versions/v1.1_fixes` | The same single-file app with its bugs fixed. The Choose Date button works on the first click, new transactions start on today's date, the pie chart shows expenses as positive numbers, and a missing or non-numeric amount gives a message instead of failing. Income is no longer one of the expense categories. |
| v2.0 | `earlier-versions/v2.0_saving-and-export` | The money logic moved into `wallet.py`, with unit tests. Transactions are saved to a file and loaded at start-up, and you can delete a transaction or export them to CSV. |
| v3.0 | the main folder | The monthly chart and the monthly budgets. |
