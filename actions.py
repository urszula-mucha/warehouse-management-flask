"""
File with business logic.
Flask replaces previous "print()" and "input()" parts
"""
import functools

#===============================================================================
#                              DECORATORS
#===============================================================================

def autosave(func):
    # Applied only to operations which mutate the data. Checks if operation worked before saving.
    @functools.wraps(func)
    def wrapper(self, *args, **kwargs):
        result = func(self, *args, **kwargs)

        #check if the action actually worked
        if isinstance(result, dict) and result.get("success"):
            self.repo.save_state()

        return result
    return wrapper

#===============================================================================
#                                ACTUAL CLASS
#===============================================================================

class Actions:
    def __init__(self, repo):
        self.repo = repo

#===============================================================================
#                                  ABOUT MONEY
#===============================================================================
    def get_balance(self):
        #Show current balance.
        return self.repo.balance

    @autosave
    def adjust_balance(self, operation_type, amount):
        #Add/ remove money from the account

        if amount <= 0:
            return {"success": False, "message": "Amount must be positive"}

        if operation_type == "add":
            self.repo.balance += amount
        elif operation_type == "subtract":
            if amount > self.repo.balance:
                return {"success": False, "message": "Not enough money to subtract."}
            self.repo.balance -= amount
        else:
            return {"success": False, "message": "Unknown operation type."}

        self.repo.balance = round(self.repo.balance, 2)
        self.repo.log_operations(
            f"Balance changed by {amount:.2f}, new balance: {self.repo.balance:.2f}"
        )
        return {"success": True, "message": f"Balance changed successfully. New balance: {self.repo.balance:.2f}"}

#===============================================================================
#                         SELL AND BUY
# ==============================================================================
    @autosave
    def sale(self, item_name, quantity, sell_price):
        #Sell items from the warehouse
        warehouse = self.repo.warehouse

        if not warehouse:
            return {"success": False, "message": "Warehouse is empty!"}

        if item_name not in warehouse:
            return {"success": False, "message": "Item is not in warehouse!"}

        if quantity <= 0:
            return {"success": False, "message": "Quantity must be positive."}

        available = warehouse[item_name]["Quantity"]
        if quantity > available:
            return {"success": False, "message": f"Only {available} available. Can't sell {quantity}"}

        #When all ok:
        warehouse[item_name]["Quantity"] -= quantity
        earnings = round(sell_price * quantity, 2)
        self.repo.balance += earnings
        self.repo.balance = round(self.repo.balance, 2)

        remaining = warehouse[item_name]["Quantity"]
        self.repo.log_operations(
            f"{quantity} of {item_name} sold for {earnings:.2f}."
            f"Balance: {self.repo.balance:.2f}. {remaining} left."
        )

        return {"success": True,
                "message": f"Sold {quantity} x {item_name} for {earnings:.2f}. Balance: {self.repo.balance:.2f}."
                }

    @autosave
    def purchase(self, item_name, cost, quantity, sell_price):
        # Buying new items and adding them to the warehouse

        if cost <= 0 or quantity <= 0 or sell_price <= 0:
            return {"success": False, "message": "All numbers must be positive!"}

        total = round(cost * quantity, 2)

        item_name = item_name.capitalize()

        #context-aware check of the balance, before the operation.
        if total > self.repo.balance:
            return {"success": False,
                    "message": f"Not enough money for this buy! Need {total:.2f}, have {self.repo.balance:.2f} left."}

        #All ok - checks passed
        self.repo.balance -= total
        self.repo.balance = round(self.repo.balance, 2)
        warehouse =  self.repo.warehouse

        if item_name in warehouse:
            warehouse[item_name]["Quantity"] += quantity
            warehouse[item_name]["Price"] = sell_price
            self.repo.log_operations(
                f"{item_name} restocked: ${warehouse[item_name]["Quantity"]} "
                f"units at {sell_price:.2f} each. Balance: {self.repo.balance:.2f} "
            )
        else:
            warehouse[item_name] = {"Quantity": quantity, "Price": sell_price}
            self.repo.log_operations(
                f"{quantity} x {item_name} purchased for {sell_price:.2f} each. "
                f"Balance: {self.repo.balance:.2f}"
            )

        return {"success": True,
                "message": f"Purchase complete! Balance: {self.repo.balance:.2}"}

#===============================================================================
#                      STATUS - ITEMS AND HISTORY
#===============================================================================
    def get_filtered_operations(self, start=None, end=None):
        #review past operations within optional range.
        operations = self.repo.operations

        if not operations:
            return {"success": False, "message": "No operations recorded yet.",
                    "operations": [], "total": 0}

        total = len(operations)

        if start is None:
            start = 1
        if end is None:
            end = total

        if start < 1 or end > total or start > end:
            return {
                "success": False,
                "message": f"Invalid range. Must be between 1 and {total}.",
                "operations": [],
                "total": total
            }

        sliced = operations[start -1 : end]
        return {
            "success": True, "message": "", "operations": sliced, "start": start, "end": end, "total": total
        }

    def show_warehouse(self):
        return self.repo.warehouse

    def get_item(self, item_name):
        #Checking status of a single item
        warehouse = self.repo.warehouse

        if not warehouse:
            return {"success": False, "message": "Warehouse is empty!"}

        if item_name not in warehouse:
            return {"success": False, "message": f"'{item_name}' not found in the warehouse."}

        info = warehouse[item_name]
        low_stock_items = self.repo.get_low_stock_items()
        is_low = item_name in low_stock_items

        self.repo.log_operations(
            f"{item_name} checked. {'Low on stock!' if is_low else 'Stock is ok.'}"
        )

        return {
            "success": True,
            "item_name": item_name,
            "quantity": info["Quantity"],
            "price": info["Price"],
            "is_low": is_low
        }