import tkinter as tk
from tkinter import *
from tkinter import ttk
from tkinter import messagebox
from tkcalendar import Calendar
import matplotlib.pyplot as plt


root =tk.Tk() 
root.title("Wallet Tracker")
root.geometry("350x700")
root.configure(bg="#1F1F1F")  

style = ttk.Style()
style.configure("TButton", font=("Helvetica", 12), background="#363636", foreground="#1F1F1F")  
style.configure("TLabel", font=("Helvetica", 12), background="#1F1F1F", foreground="#FFFFFF")
style.configure("TEntry", font=("Helvetica", 12), background="#363636", foreground="#1F1F1F")  


transactions = []   
balance = 0.0      
show_calendar = False


def read_amount(entry, allow_zero=False):
    try:
        amount = float(entry.get())
    except ValueError:
        messagebox.showerror("Invalid amount", "Please enter a number, for example 250.")
        return None
    if amount < 0 or (amount == 0 and not allow_zero):
        messagebox.showerror("Invalid amount", "The amount must be greater than zero.")
        return None
    return amount



def set_initial_balance():
    global balance 
    initial_balance = read_amount(entry_initial_balance, allow_zero=True)
    if initial_balance is None:
        return
    balance = initial_balance
    label_balance.config(text=f"Balance: IRR {balance:.2f}")
    entry_initial_balance.config(state=tk.DISABLED)
    button_set_balance.config(state=tk.DISABLED)
    entry_amount.config(state=tk.NORMAL)
    category_menu.config(state=tk.NORMAL)
    transaction_menu.config(state=tk.NORMAL)
    cal.config(state="normal")
    button_add.config(state=tk.NORMAL)


def add_transaction():
    amount = read_amount(entry_amount)
    if amount is None:
        return
    category = category_opt.get()
    transaction_type = transaction_opt.get()
    date = cal.get_date()
    
    if transaction_type == "Income":
        transactions.append(("Income", amount, date))
    else:
        transactions.append((category, -amount, date))
    
    update_balance()
    update_transactions()
    
    entry_amount.delete(0, tk.END)


def toggle_calendar():
    global show_calendar
    show_calendar = not show_calendar
    if show_calendar:
        cal.grid(row=6, columnspan=4)
    else:
        cal.grid_forget()


def update_balance():
    global balance
    transaction_amount = float(entry_amount.get())
    if transaction_opt.get() == "Expense":
        transaction_amount *= -1
    balance += transaction_amount
    label_balance.config(text=f"Balance: IRR {balance:.2f}")


def update_transactions():
    transactions_text.config(state=tk.NORMAL)
    transactions_text.delete(1.0, tk.END)
    for category, amount, date in transactions:
        transactions_text.insert(tk.END, f"Date: {date}\n")
        transactions_text.insert(tk.END, f"{category}: IRR {amount:.2f}\n")
    transactions_text.config(state=tk.DISABLED)


def show_summary_and_graph():
    category_expenses = {}
    
    for category, amount, _ in transactions:
        if category != "Income" and amount < 0:
            if category in category_expenses:
                category_expenses[category] += amount
            else:
                category_expenses[category] = amount

    existing_categories = [category for category, amount in category_expenses.items() if amount < 0]
    existing_amounts = [-category_expenses[category] for category in existing_categories]

    if not existing_categories:
        transactions_text.config(state=tk.NORMAL)
        transactions_text.insert(tk.END, "No expenses to display.\n")
        transactions_text.config(state=tk.DISABLED)
        return

    total_expenses = sum(existing_amounts)

    category_percentages = [(category, ((-1*amount) / total_expenses) * 100) for category, amount in category_expenses.items()]
    
    
    percentages = [percentage for _, percentage in category_percentages]
    labels = [f"{category}: IRR {amount:.2f} ({percentage:.2f}%)" for category, amount, percentage in zip(existing_categories, existing_amounts, percentages)]
    
    #pie chart:
    plt.figure(figsize=(8, 8))
    plt.pie(percentages, labels=labels, autopct='%1.2f%%', startangle=140)
    plt.axis('equal')
    plt.title("Expense Categories")

    #summary text:
    summary_text = f"Summary:\n\n"
    summary_text += f"Total Income: IRR {sum(amount for _, amount, _ in transactions if amount > 0):.2f}\n"
    summary_text += f"Total Expenses: IRR {-sum(amount for _, amount, _ in transactions if amount < 0):.2f}\n"
    summary_text += f"Remaining Balance: IRR {balance:.2f}\n"

    plt.gcf().text(0.1, 0.02, summary_text, fontsize=10)

    plt.tight_layout()
    plt.show()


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
transactions_text = tk.Text(root, height=10, width=40)
transactions_text.config(state=tk.DISABLED)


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
button_show_summary.grid(row=10, columnspan=2, padx=10, pady=5)
transactions_text.grid(row=8, columnspan=2, padx=10, pady=5)


root.mainloop()
