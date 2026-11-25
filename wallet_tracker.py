import sys
from pathlib import Path

import tkinter as tk
from tkinter import *
from tkinter import ttk
from tkinter import filedialog
from tkinter import messagebox
from tkcalendar import Calendar
import matplotlib.pyplot as plt
from datetime import date

from wallet import Wallet, parse_amount


root =tk.Tk() 
root.title("Wallet Tracker")
root.configure(bg="#1F1F1F")  

style = ttk.Style()
style.configure("TButton", font=("Helvetica", 12), background="#363636", foreground="#1F1F1F")  
style.configure("TLabel", font=("Helvetica", 12), background="#1F1F1F", foreground="#FFFFFF")
style.configure("TEntry", font=("Helvetica", 12), background="#363636", foreground="#1F1F1F")  


def data_file():
    # a PyInstaller .exe unpacks itself into a temporary folder, so keep the data next to the .exe instead
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent / "wallet_data.json"
    return Path(__file__).parent / "wallet_data.json"


DATA_FILE = data_file()
wallet = Wallet.load(DATA_FILE)
show_calendar = False


def set_initial_balance():
    try:
        wallet.initial_balance = parse_amount(entry_initial_balance.get(), allow_zero=True)
    except ValueError as problem:
        messagebox.showerror("Invalid amount", str(problem))
        return
    wallet.save(DATA_FILE)
    update_display()


def add_transaction():
    try:
        amount = parse_amount(entry_amount.get())
    except ValueError as problem:
        messagebox.showerror("Invalid amount", str(problem))
        return
    when = cal.selection_get() or date.today()
    wallet.add_transaction(transaction_opt.get(), category_opt.get(), amount, when)
    wallet.save(DATA_FILE)
    entry_amount.delete(0, tk.END)
    update_display()
    check_budget(transaction_opt.get(), category_opt.get(), when)


def toggle_calendar():
    global show_calendar
    show_calendar = not show_calendar
    if show_calendar:
        cal.grid(row=6, columnspan=4)
    else:
        cal.grid_forget()


def update_display():
    label_balance.config(text=f"Balance: IRR {wallet.balance:.2f}")
    transactions_list.delete(0, tk.END)
    for t in wallet.transactions:
        transactions_list.insert(tk.END, f"{t['date']}  {t['category']:<20}{t['amount']:>10.2f}")
    transactions_list.see(tk.END)


def show_summary_and_graph():
    expense_totals = wallet.expense_totals()
    if not expense_totals:
        messagebox.showinfo("Summary", "There are no expenses to show yet.")
        return

    categories = list(expense_totals)
    amounts = [expense_totals[category] for category in categories]
    total_expenses = sum(amounts)

    labels = [f"{category}: IRR {amount:.2f} ({amount / total_expenses * 100:.2f}%)"
              for category, amount in zip(categories, amounts)]

    #pie chart:
    plt.figure(figsize=(11, 8))
    plt.pie(amounts, labels=labels, autopct='%1.2f%%', startangle=140)
    plt.axis('equal')
    plt.title("Expense Categories")

    #summary text:
    summary_text = f"Summary:\n\n"
    summary_text += f"Total Income: IRR {wallet.total_income():.2f}\n"
    summary_text += f"Total Expenses: IRR {wallet.total_expenses():.2f}\n"
    summary_text += f"Remaining Balance: IRR {wallet.balance:.2f}\n"

    plt.gcf().text(0.1, 0.02, summary_text, fontsize=10)

    plt.subplots_adjust(left=0.25, right=0.75, top=0.9, bottom=0.2)  # leaves room for the long labels
    plt.show()


def delete_selected():
    chosen = transactions_list.curselection()
    if not chosen:
        messagebox.showinfo("Delete", "Select a transaction in the list first.")
        return
    wallet.delete_transaction(chosen[0])
    wallet.save(DATA_FILE)
    update_display()


def export_csv():
    path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV file", "*.csv")])
    if path:
        wallet.export_csv(path)



def show_monthly_chart():
    totals = wallet.monthly_totals()
    if not totals:
        messagebox.showinfo("Monthly chart", "Add some transactions first.")
        return

    months = [month for month, income, expenses in totals]
    positions = list(range(len(months)))

    plt.figure(figsize=(8, 5))
    plt.bar([p - 0.2 for p in positions], [income for month, income, expenses in totals], width=0.4, label="Income")
    plt.bar([p + 0.2 for p in positions], [expenses for month, income, expenses in totals], width=0.4, label="Expenses")
    plt.xticks(positions, months)
    plt.ylabel("IRR")
    plt.title("Income and expenses per month")
    plt.margins(y=0.2)  # room above the bars for the legend
    plt.legend()
    plt.tight_layout()
    plt.show()



def check_budget(kind, category, when):
    if kind != "Expense":
        return
    over = wallet.over_budget(category, when)
    if over > 0:
        messagebox.showwarning("Over budget", f"You are IRR {over:.2f} over your monthly budget for {category}.")


def set_budget():
    try:
        limit = parse_amount(entry_budget.get(), allow_zero=True)
    except ValueError as problem:
        messagebox.showerror("Invalid amount", str(problem))
        return
    wallet.set_budget(category_opt.get(), limit)
    wallet.save(DATA_FILE)
    entry_budget.delete(0, tk.END)
    update_budget_label()


def update_budget_label(*_):
    limit = wallet.budgets.get(category_opt.get())
    if limit:
        label_budget.config(text=f"Monthly budget: IRR {limit:.2f}")
    else:
        label_budget.config(text="Monthly budget: not set")



#buttons & ...
label_initial_balance = ttk.Label(root, text="Enter Initial Balance:")
entry_initial_balance = ttk.Entry(root)
button_set_balance = ttk.Button(root, text="Set Balance", command=set_initial_balance)

label_amount = ttk.Label(root, text="Enter Amount:")
label_category = ttk.Label(root, text="Select Category:")
label_transaction = ttk.Label(root, text="Select Transaction Type:")
label_balance = ttk.Label(root, text="Balance: IRR 0.00")

entry_amount = ttk.Entry(root)
category_opt = tk.StringVar(root)
category_opt.set("Food & Drinks")
category_menu = ttk.OptionMenu(root, category_opt,
    "Food & Drinks", "Food & Drinks", "Shopping", "Housing", "Transportation", "Vehicle",
    "Life & Entertainment", "Communication, PC", "Financial expenses",
    "Investments", "Others")


transaction_opt = tk.StringVar(root)
transaction_opt.set("Expense")
transaction_menu = ttk.OptionMenu(root, transaction_opt, "Expense","Expense", "Income")

cal = Calendar(root, selectmode="day")
cal.grid(row=6, column=1)
cal.grid_forget()


button_toggle_calendar = ttk.Button(root, text="Choose Date", command=toggle_calendar)
button_add = ttk.Button(root, text="Add Transaction", command=add_transaction)
button_show_summary = ttk.Button(root, text="Show Summary", command=show_summary_and_graph)
button_monthly = ttk.Button(root, text="Monthly Chart", command=show_monthly_chart)
label_budget = ttk.Label(root, text="Monthly budget: not set")
entry_budget = ttk.Entry(root)
button_budget = ttk.Button(root, text="Set Budget", command=set_budget)
button_delete = ttk.Button(root, text="Delete Selected", command=delete_selected)
button_export = ttk.Button(root, text="Export CSV", command=export_csv)
transactions_list = tk.Listbox(root, height=10, width=44, font=("Courier", 9))


#placements:

label_initial_balance.grid(row=0, column=0, padx=10, pady=5, sticky="w")
entry_initial_balance.grid(row=0, column=1, padx=10, pady=5)
button_set_balance.grid(row=1, columnspan=2, padx=10, pady=5)

label_amount.grid(row=2, column=0, padx=10, pady=5, sticky="w")
label_category.grid(row=3, column=0, padx=10, pady=5, sticky="w")
label_transaction.grid(row=4, column=0, padx=10, pady=5, sticky="w")
label_balance.grid(row=7, column=0, padx=10, pady=5, sticky="w")

entry_amount.grid(row=2, column=1, padx=10, pady=5)
category_menu.grid(row=3, column=1, padx=10, pady=5)
transaction_menu.grid(row=4, column=1, padx=10, pady=5)
button_toggle_calendar.grid(row=5, column=0, padx=10, pady=5)
button_add.grid(row=5, column=1, padx=10, pady=5)
button_show_summary.grid(row=10, column=0, padx=10, pady=5)
button_monthly.grid(row=10, column=1, padx=10, pady=5)
label_budget.grid(row=11, columnspan=2, padx=10, pady=5)
entry_budget.grid(row=12, column=0, padx=10, pady=5)
button_budget.grid(row=12, column=1, padx=10, pady=5)
transactions_list.grid(row=8, columnspan=2, padx=10, pady=5)
button_delete.grid(row=9, column=0, padx=10, pady=5)
button_export.grid(row=9, column=1, padx=10, pady=5)


if wallet.initial_balance:
    entry_initial_balance.insert(0, f"{wallet.initial_balance:g}")

category_opt.trace_add("write", update_budget_label)
update_budget_label()

update_display()

if __name__ == "__main__":
    root.mainloop()
