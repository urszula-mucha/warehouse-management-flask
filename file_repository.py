import json

# Class responsible for managing files
class FileRepository:
    def __init__(self):
        self.balance = self._load_balance()
        self.operations = self._load_operations()
        self.warehouse = self._load_warehouse()

    # company account money value - file or made-up number to start with something
    def _load_balance(self):
        try:
            with open("current_account_balance.txt", "r") as file:
                return float(file.read())
        except (FileNotFoundError, ValueError):
            return 500.0

    # register of operations done by the user - file or empty list
    def _load_operations(self):
        try:
            with open("operations.json", "r") as file:
                return json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    # warehouse items with their price and quantity - file, or made-up stock to start with something
    def _load_warehouse(self):
        try:
            with open("warehouse.json", "r") as file:
                return json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            return {
                "Lemon": {"Quantity": 115, "Price": 0.5},
                "Cauliflower": {"Quantity": 80, "Price": 1},
                "Basket": {"Quantity": 31, "Price": 8.3}
            }

    # SAVING THE STATE OF A COMPANY
    def save_state(self):
        with open("current_account_balance.txt", "w") as file:
            file.write(str(self.balance))
        with open("operations.json", "w") as file:
            json.dump(self.operations, file, indent=4)
        with open("warehouse.json", "w") as file:
            json.dump(self.warehouse, file, indent=4)

    # CONVENIENCE METHOD
    def get_low_stock_items(self, threshold=50):
        # Return list of items with quantity below the threshold.
        return [
            item
            for item, info in self.warehouse.items()
            if info["Quantity"] < threshold
        ]

    # Adding info to the operations history
    def log_operations(self, message):
        self.operations.append(message)