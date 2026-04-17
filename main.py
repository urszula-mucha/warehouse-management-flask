from flask import Flask
from actions import Actions, select_from_list
from file_repository import FileRepository
from manager import Manager

app = Flask(__name__)

# ACTUAL PROGRAM

if __name__ == "__main__":
    app.run()

    print("Welcome to the Accounting System!")
    print("=" * 50)

    #Managing files
    repo = FileRepository()

    #Managing logic, based on eventual files
    actions = Actions(repo)

    #ROuting the commands, based on actions
    manager = Manager(actions)

    #Main loop to ask the user about the operation until they choose "End"
    while True:
        command_chosen = select_from_list(manager.commands, "command")
        if not manager.assign(command_chosen):
            break