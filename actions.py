"""
This file has:
- Business logic
- Connection to files through dependency injection of file_repository
- Decorators
- other helper functions.
In general actions.
"""
import functools


# DECORATORS
def log_operations(func):
    # Prints a header before every user operation and then auto-saves after.
    @functools.wraps(func) #adding line to preserve the name of actual function, instead calling all "wrapper"
    def wrapper(self, *args, **kwargs):
        name = func.__name__
        print(f"\n{"="*50}")
        print(f"Starting operation: {name}")
        print(f"{"="*50}")

        result = func(self, *args, **kwargs)

        self.repo.save_state()
        print(f"\n Operation '{name}' completed. Status saved.")
        return result
    return wrapper

def require_positive_balance(func):
    # Doesn't let you make operations if account balance is 0 or less
    @functools.wraps(func)
    def wrapper(self, *args, **kwargs):
        if self.repo.balance <= 0:
            print("Can't proceed - account balance is {self.repo.balance:.2f}.")
            print("Add funds with the 'balance' command.")
            return
        return func(self, *args, **kwargs)
    return wrapper

# HELPER
def select_from_list(options, name):
    #Choosing an option from the menu
    for i, option in enumerate(options, start=1):
        print(f" {i}) {option}")

    while True:
        user_entry = input("Option: ")
        try:
            choice = int(user_entry) -1
        except ValueError:
            print(f"Please write a number of the chosen {name}.")
            continue
        if 0 <= choice < len(options):
            print(f"You've chosen {name}: {options[choice]}")
            return options[choice]
        else:
            print(f"Select a valid number.")

# ACTUAL CLASS
class Actions:
    def __init__(self, repo):
        self.repo = repo

    @log_operations
    def balance(self):
        #Add/ remove money from the account
        print(f"Current balance: {self.repo.balance:.2f}")
        print("Write a negative number to remove, positive to add money.")

        try:
            amount = float(input("Amount: "))
        except ValueError:
            print("Write a valid number.")
            return

        self.repo.balance += amount
        self.repo.balance = round(self.repo.balance, 2)
        self.repo.log_operations(
            f"Balance changed by {amount:.f}, new balance: {self.repo.balance:.2f}"
        )
        print(f"\nNew balance: {self.repo.balance:.2f}") #Decided to "repeat" the info
        # for more human-friendly formatting in the instant notification

    @log_operations
    @require_positive_balance
    def sale(self):
        #Sell items from the warehouse
        warehouse = self.repo.warehouse

        if not warehouse:
            print("Warehouse is empty!")
            return

        print("Sell products from the warehouse:")
        item_name = select_from_list(list(warehouse.keys()), "item")

        while True:
            try:
                sold = int(input(f"How many {item_name} are you selling?"))
            except ValueError:
                print("Enter a valid umber.")
                continue
            if sold <= 0:
                print("Amount must be positive!")
                continue
            if sold > warehouse[item_name]["Quantity"]:
                print(f"Not enough items! Only {warehouse[item_name]["Quantity"]} available.")
                continue

            #When all ok:
            warehouse[item_name]["Quantity"] -= sold
            earnings = round(warehouse[item_name]["Price"] * sold, 2)
            self.repo.balance += earnings
            self.repo.balance = round(self.repo.balance, 2)

            remaining = warehouse[item_name]["Quantity"]
            self.repo.log_operations(
                f"{sold} of {item_name} sold for {earnings:.2f}."
                f"Balance: {self.repo.balance}. {remaining} left."
            )
            print(f"Sold {sold} x {item_name} for {earnings:.2f}.")
            print(f"Balance: {self.repo.balance}. There is {remaining} left.")
            return

    @log_operations
    @require_positive_balance
    def purchase(self):
        # Buying new items and adding them to the warehouse
        print(f"Available funds: {self.repo.balance:.2f}")

        while True:
            item_name = input("Item name: ").capitalize()

            while True:
                try:
                    cost = float(input("Cost per unit: "))
                    if cost <= 0:
                        print("Number must be positive!")
                        continue
                    break
                except ValueError:
                    print("Enter a valid number.")

            while True:
                try:
                    quantity = int(input("How many?: "))
                    if quantity <= 0:
                        print("Number must be positive!")
                        continue
                    break
                except ValueError:
                    print("Enter a valid number.")

            while True:
                try:
                    sell_price = float(input("Selling price per unit: "))
                    if sell_price <= 0:
                        print("Number must be positive!")
                        continue
                    break
                except ValueError:
                    print("Enter a valid number.")

            total = round(cost * quantity, 2)

            #context-aware check of the balance, before the operation. Different than decorator
            if total > self.repo.balance:
                print(f"Not enough money for this buy!")
                continue

            #All ok - checks passes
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

            print(f"\nPurchase complete! Balance: {self.repo.balance}")
            return

    @log_operations
    def account(self):
        #Show current balance.
        print(f"\nCurrent account balance: {self.repo.balance:.2f}")
        self.repo.log_operations(f"Account checked. Balance: {self.repo.balance:.2f}")

    @log_operations
    def list_items(self):
        #Show all items in warehouse
        warehouse = self.repo.warehouse

        if not warehouse:
            print("Warehouse is empty!")
            return

        print(f"\n{'Item':<15} {'Quantity':<15} {'Price':<15}")
        print("-"*50)
        for item, info in warehouse.items():
            print(f"{item:<15} {info['Quantity']:<15} {info['Price']:<15.2f}")

        low = self.repo.get_low_stock_items()
        if low:
            names = ", ".join(low)
            print(f"\n Low stock: {names}")
            self.repo.log_operations(f"Warehouse listed. Low stock: {names}")
        else:
            self.repo.log_operations("Warehouse listed. All stock is ok.")

    @log_operations
    def warehouse_check(self):
        #Checking status of a single item
        warehouse = self.repo.warehouse

        if not warehouse:
            print("Warehouse is empty!")
            return

        item_name = select_from_list(list(warehouse.keys()), "item")
        info = warehouse[item_name]

        print(f"\n{'Item':<15} {'Quantity':<15} {'Price':<15}")
        print(f"{item_name:<15} {info['Quantity']:<15} {info['Price']:<15.2f}")

        low = self.repo.get_low_stock_items()
        if item_name in low:
            print(f"\n {item_name} is low on stock.")
            self.repo.log_operations(f"{item_name} checked. It's low on stock.")
        else:
            self.repo.log_operations(f"{item_name} checked. Stock is ok.")

    @log_operations
    def review(self):
        #review past operations within optional range.
        operations = self.repo.operations

        if not operations:
            print("No operations recorded yet.")
            return

        total = len(operations)
        while True:
            print(f"There are {total} operations recorded.")
            start_input = input("Start number (blank = first): ")
            end_input = input("End number (blank = last): ")

            try:
                start = int(start_input) - 1 if start_input else 0
                end = int(end_input) if end_input else total
            except ValueError:
                print("Enter a valid number.")
                continue

            if start < 0 or end > total or start >= end:
                print("Invalid range.")
                continue

            print("\nOperations history:")
            for i, op in enumerate(operations[start:end], start = start + 1):
                print(f" {i}. {op}")
            return