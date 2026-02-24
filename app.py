from flask import Flask, render_template, request, redirect
import csv
from datetime import datetime
from collections import defaultdict

app = Flask(__name__)

FILE_NAME = "expenses.csv"
BUDGET_FILE = "budget.txt"

def init_files():
    try:
        with open(FILE_NAME, "x", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Date", "Amount", "Category", "Description"])
    except FileExistsError:
        pass

    try:
        with open(BUDGET_FILE, "x") as f:
            f.write("10000")
    except FileExistsError:
        pass

def get_budget():
    with open(BUDGET_FILE, "r") as f:
        return float(f.read().strip())

def set_budget(value):
    with open(BUDGET_FILE, "w") as f:
        f.write(str(value))

@app.route("/", methods=["GET", "POST"])
def index():
    selected_month = request.args.get("month", "")

    if request.method == "POST":
        if "set_budget" in request.form:
            set_budget(request.form["budget"])
            return redirect("/")

        amount = request.form["amount"]
        category = request.form["category"]
        description = request.form["description"]
        date = datetime.now().strftime("%Y-%m-%d")

        with open(FILE_NAME, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([date, amount, category, description])

        return redirect("/")

    expenses = []
    total = 0
    summary = defaultdict(float)

    with open(FILE_NAME, "r") as f:
        reader = csv.reader(f)
        next(reader)
        for row in reader:
            if selected_month:
                if row[0][:7] != selected_month:
                    continue

            expenses.append(row)
            amt = float(row[1])
            total += amt
            summary[row[2]] += amt

    budget = get_budget()
    alert = total > budget

    return render_template(
        "index.html",
        expenses=expenses,
        total=total,
        summary=summary,
        month=selected_month,
        alert=alert,
        budget=budget
    )

@app.route("/reset")
def reset():
    with open(FILE_NAME, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Date", "Amount", "Category", "Description"])
    return redirect("/")

if __name__ == "__main__":
    init_files()
    app.run(debug=True)