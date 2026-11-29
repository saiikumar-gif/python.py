import csv
import os
from datetime import datetime, date

FILE = "subscriptions.csv"
def load_data():
    if not os.path.exists(FILE):
        with open(FILE, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Name", "Date", "Cost", "Category"])

    with open(FILE, "r", newline="") as f:
        return list(csv.DictReader(f))
  
def save_data(records):
    with open(FILE, "w", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=["Name", "Date", "Cost", "Category"]
        )
        writer.writeheader()
        writer.writerows(records)

def add_subscription():
    records = load_data()

    name = input("Enter subscription name: ").strip()
    if not name:
        print("Name cannot be empty!")
        return

    try:
        renewal = input("Enter renewal date (YYYY-MM-DD): ")
        datetime.strptime(renewal, "%Y-%m-%d")

        cost = float(input("Enter subscription cost: "))
        if cost <= 0:
            print("Cost must be positive!")
            return

    except ValueError:
        print("Invalid date or cost!")
        return

    category = input("Enter category: ").strip() or "Other"

    records.append({
        "Name": name,
        "Date": renewal,
        "Cost": cost,
        "Category": category
    })

    save_data(records)
    print("Subscription added successfully!")

def view_subscriptions():
    records = load_data()

    print("\n--- SUBSCRIPTION LIST ---")
    if not records:
        print("No subscriptions found.")
        return

    for item in records:
        print(item)

def search_subscription():
    records = load_data()
    keyword = input("Enter subscription name: ").lower()

    found = False
    for item in records:
        if keyword in item["Name"].lower():
            print(item)
            found = True

    if not found:
        print("Subscription not found.")

def expense_summary():
    records = load_data()

    total = sum(float(item["Cost"]) for item in records)

    print("\n--- EXPENSE SUMMARY ---")
    print("Total subscriptions:", len(records))
    print("Total expense: Rs.", round(total, 2))

    if records:
        print("Average cost: Rs.", round(total / len(records), 2))

def check_reminders():
    records = load_data()
    today = date.today()

    print("\n--- RENEWAL REMINDERS ---")
    for item in records:
        renewal = datetime.strptime(
            item["Date"], "%Y-%m-%d"
        ).date()

        if renewal < today:
            print(item["Name"], "- OVERDUE")
        elif (renewal - today).days <= 7:
            print(item["Name"], "- RENEWAL SOON")

def delete_subscription():
    records = load_data()
    name = input("Enter name to delete: ").lower()

    updated = [
        item for item in records
        if item["Name"].lower() != name
    ]

    if len(updated) == len(records):
        print("Subscription not found.")
    else:
        save_data(updated)
        print("Subscription deleted successfully!")

def create_chart():
    import csv
    import matplotlib.pyplot as plt

    with open("subscriptions.csv") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        print("No data available.")
        return

    rows.sort(key=lambda r: float(r["Cost"]))
    names = [r["Name"].title() for r in rows]
    costs = [float(r["Cost"]) for r in rows]
    cats = sorted(set(r["Category"] for r in rows))
    cmap = {c: plt.cm.tab10(i) for i, c in enumerate(cats)}

    fig, ax = plt.subplots(figsize=(10, max(4, len(rows) * 0.5)))
    bars = ax.barh(names, costs, color=[cmap[r["Category"]] for r in rows])
    ax.bar_label(bars, labels=[f"₹{c:.0f}" for c in costs], padding=3)
    ax.set_title("Subscription Cost Comparison")
    ax.set_xlabel("Cost (Rs.)")
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=cmap[c]) for c in cats],
              labels=[c.title() for c in cats], title="Category")
    plt.tight_layout()
    plt.savefig("subscription_chart.png")
    plt.show()
def main():
  while True:
        print("\n===== SUBSCRIPTION REMINDER =====")
        print("1. Add Subscription")
        print("2. View Subscriptions")
        print("3. Search Subscription")
        print("4. Expense Summary")
        print("5. Check Renewal Reminders")
        print("6. Delete Subscription")
        print("7. Generate Cost Chart")
        print("8. Exit")
        choice = input("Enter your choice: ")

        if choice == "1":
            add_subscription()
        elif choice == "2":
            view_subscriptions()
        elif choice == "3":
            search_subscription()
        elif choice == "4":
            expense_summary()
        elif choice == "5":
            check_reminders()
        elif choice == "6":
            delete_subscription()
        elif choice == "7":
            create_chart()
        elif choice == "8":
            print("Thank you for using Subscription Reminder")
            break
        else:
            print("Invalid choice")
if __name__ == "__main__":
    main()