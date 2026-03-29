#THE MANAGER CLASS
class Manager:

    def __init__(self, actions):
        self.actions = actions

        # Possible commands of operation as dictionary
        self.command_map = {
            "Balance": self.actions.balance,
            "Sale": self.actions.sale,
            "Purchase": self.actions.purchase,
            "Account": self.actions.account,
            "List": self.actions.list_items,
            "Warehouse": self.actions.warehouse_check,
            "Review": self.actions.review,
        }

        #List of keys from commands dictionary + Ending the operations
        self.commands = list(self.command_map.keys()) + ["End"]

    # Takes a command name and runs the matching operation.
    def assign(self, command_name):

        if command_name == "End":
            self.actions.repo.save_state()
            print("\nOperations completed. State saved.")
            return False  # Stop the main loop

        # Look up the command
        action = self.command_map.get(command_name)

        if action:
            action()
        else:
            print(f"Unknown command: {command_name}")
        return True