from flask import Flask, render_template, request, url_for, redirect
from actions import Actions
from file_repository import FileRepository

app = Flask(__name__)

#Managing files
repo = FileRepository()

#Managing logic, based on eventual files
actions = Actions(repo)

# ==============================================================================
# Routing for dashboard (index.html)
# GET - show the account balance and stock
# ==============================================================================
@app.route("/")
def index():
    balance = actions.get_balance()
    warehouse = actions.show_warehouse()

    #Count total items
    total_items = sum(info["Quantity"] for info in warehouse.values())

    low_stock = repo.get_low_stock_items()

    # Filling the HTML template with basic variables
    return render_template(
        'index.html',
        balance = f"{balance:.2f}",
        total_items = total_items,
        warehouse = warehouse,
        low_stock = low_stock
    )

# ==============================================================================
# Routing for balance change (balance.html)
# GET - show the form
# POST - process the submitted data
# ==============================================================================
@app.route("/balance", methods=["GET", "POST"])
def balance():
    if request.method == "POST":
        operation_type = request.form.get("operation_type")
        try:
            amount = float(request.form.get("amount", 0))
        except ValueError:
            return render_template("balance.html",
                                   balance=f"{actions.get_balance():.2f}",
                                   error="Enter a valid number.")

        result = actions.adjust_balance(operation_type, amount)

        if result["success"]:
            #Go back to main page after successful action
            return redirect(url_for("index"))
        else:
            return render_template("balance.html",
                                   balance=f"{actions.get_balance():.2f}",
                                   error=result["message"])

    return render_template("balance.html", balance=f"{actions.get_balance():.2f}")

# ==============================================================================
# Routing for purchase action (purchase.html) GET/POST
# ==============================================================================
@app.route("/purchase", methods=["GET", "POST"])
def purchase():
    if request.method == "POST":
        try:
          item_name = request.form.get("item_new_name", "").strip()
          cost = float(request.form.get("item_new_cost", 0))
          quantity = int(request.form.get("item_new_quantity", 0))
          sell_price = float(request.form.get("item_new_price", 0))
        except ValueError:
            return render_template("purchase.html", balance=f"{actions.get_balance():.2f}",
                                   error="Enter a valid number.")

        if not item_name:
            return render_template("purchase.html", balance=f"{actions.get_balance():.2f}",
                                   error="Item name can't be empty.")

        result = actions.purchase(item_name, cost, quantity, sell_price)

        if result["success"]:
            return redirect(url_for("index"))
        else:
            return render_template("purchase.html", balance=f"{actions.get_balance():.2f}",
                                   error=result["message"])

    return render_template("purchase.html", balance=f"{actions.get_balance():.2f}")

# ==============================================================================
# Routing for sale action (sale.html) GET/POST
# ==============================================================================
@app.route("/sale", methods=["GET", "POST"])
def sale():
    warehouse = actions.show_warehouse()
    if request.method == "POST":
        try:
            item_name = request.form.get("product_name", "").strip()
            quantity = int(request.form.get("sold", 0))
            sell_price = float(request.form.get("item_price", 0))
        except ValueError:
            return render_template("sale.html", balance=f"{actions.get_balance():.2f}",
                                   warehouse=warehouse, error="Enter a valid number.")

        result = actions.sale(item_name, quantity, sell_price)

        if result["success"]:
            return redirect(url_for("index"))
        else:
            return render_template("sale.html", balance=f"{actions.get_balance():.2f}",
                                   warehouse=warehouse, error=result["message"])

    return render_template("sale.html", balance=f"{actions.get_balance():.2f}", warehouse=warehouse)

# ==============================================================================
# Routing for operations' history (history.html) GET
# ==============================================================================
@app.route("/history")
def history():
    from_input = request.args.get("from", "").strip()
    to_input = request.args.get("to", "").strip()

    total = len(repo.operations)

    # If filter, parse the values
    try:
        start = int(from_input) if from_input else None
        end = int(to_input) if to_input else None
    except ValueError:
        all_ops = actions.get_filtered_operations()
        return render_template("history.html",
                               operations=enumerate(all_ops["operations"], start=1),
                               total=all_ops["total"],
                               error="Enter a valid number.")

    result = actions.get_filtered_operations(start, end)

    if not result["success"]:
        all_ops = actions.get_filtered_operations()
        return render_template("history.html",
                               operations=enumerate(all_ops["operations"], start=1),
                               total=all_ops["total"],
                               error=result["message"])

    #making a correct cumbering for eventual slice of data
    numbered = zip(range(result["start"], result["end"] + 1), result["operations"])
    return render_template("history.html",
                           operations=numbered,
                           total=result["total"],
                           active_from=result["start"],
                           active_to=result["end"])

# ==============================================================================
# Routing for single item - GET
# ==============================================================================
@app.route("/warehouse/<item_name>")
def warehouse_item(item_name):
    result = actions.get_item(item_name)

    if not result["success"]:
        return redirect(url_for("index"))

    return render_template("warehouse_item.html", item=result)

# ACTUAL PROGRAM
if __name__ == "__main__":
    app.run()