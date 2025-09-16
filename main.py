import argparse
from datetime import datetime
import sys
import json

DATE_FMT = "%d-%m-%Y %H:%M:%S"

#singleton storage
class Storage:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            try:
                with open("tasks.json","r") as f:
                    cls._instance._tasks = json.load(f)
            except FileNotFoundError:
                cls._instance._tasks = []
                with open("tasks.json","w") as f:
                    json.dump(cls._instance._tasks,f,ensure_ascii=False)
            cls._instance.next_id = len(cls._instance._tasks)
        return cls._instance

    def save_tasks(self, tasks) -> None:
        self._tasks = tasks
        with open ("tasks.json", "w") as f:
            json.dump(tasks,f, ensure_ascii=False)

    @property
    def tasks(self) -> list:
        return list(self._tasks)

    def next_id(self) -> int:
        if not self._tasks:
            return 0
        return max(task["id"] for task in self._tasks)+1



storage = Storage()




#handler of "add" command
def handle_add(args: argparse.Namespace) -> None:
    tasks = storage.tasks
    next_id = storage.next_id
    text = " ".join(args.text)
    if not text:
        print("Empty text of task. Task not added")
        return
    task = {
        "id": next_id,
        "text": text,
        "status": "todo",
        "createdAt": datetime.now().strftime(DATE_FMT),
        "updatedAt": datetime.now().strftime(DATE_FMT)
    }
    tasks.append(task)
    storage.save_tasks(tasks)
    print(f"Task '{text}' was added sucessfully with id {next_id}")



def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="task", description="Task Tracker CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    #add
    p_add = subparsers.add_parser("add", help = "Add a task")
    #add_arguments
    p_add.add_argument("text",nargs="+" ,help = "Description of task")
    #add_handler
    p_add.set_defaults(handler = handle_add)


    return parser

def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    try:
        args.handler(args)
    except AttributeError:
        parser.print_help()
        sys.exit(2)


if __name__ == "__main__":
    main()