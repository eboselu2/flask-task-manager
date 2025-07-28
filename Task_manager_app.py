import json
import os
from dateutil import parser
from datetime import datetime


main_filename = "tasks.json"
deleted_filename = "removed_tasks.json"
archived_filename = "archived_tasks.json"

if not os.path.exists(main_filename):
    with open("tasks.json", "w") as file:
        json.dump([], file)
    tasks = []
else:
    with open("tasks.json", "r") as file:
        tasks = json.load(file)

if not os.path.exists(deleted_filename):
    with open("removed_tasks.json", "w") as f:
        json.dump([], f)
    deleted = []
else:
    with open("removed_tasks.json", "r") as f:
        deleted = json.load(f)

if not os.path.exists(archived_filename):
    with open("archived_tasks.json", "w") as f:
        json.dump([], f)
    archived = []
else:
    with open("archived_tasks.json", "r") as f:
        archived = json.load(f)
        


def archive_tasks():
    updated_tasks = []
    now = datetime.now()
    
    for i,task in enumerate(tasks):
        time_added = datetime.fromisoformat(task["Time Added"])
        if (now - time_added).days > 30:
            archived.append(task)
            del tasks[i]
        else:
            updated_tasks.append(task)
            
        if len(updated_tasks) != len(tasks):            
            with open("archived_tasks.json", "w") as file:
                json.dump(tasks, file, indent=4)
                    
            with open("tasks.json", "w") as file:
                json.dump(archived, file, indent=4)
        
    
def main():
    archive_tasks()
    while True:
        try:
            option = int(
                input(
                    "Choose an action between 1 and 7:\n1. Add Task\n2. Remove Task\n3. View Tasks\n4. Mark as Done\n5. Sort\n6. View archived\n7. Exit "
                )
            )
        except ValueError:
            print("Invalid option!")
            continue
        if 1 <= option <= 7:
            if option == 1:
                add_task()
                continue
            elif option == 2:
                remove_task()
                continue
            elif option == 3:
                view_tasks()
                continue
            elif option == 4:
                mark_done()
                continue
            elif option == 5:
                sort()
            elif option == 6:
                view_archived()
            elif option == 7:
                exit()

        else:
            print("Input valid otpion!")
            continue


def add_task():
    # Get task
    print("\t\t||ADD TASK||")
    while True:
        task = input("Task: ").strip().capitalize()
        if task:
            break
        else:
            print("Task must have a description!")
            continue
    # Get due date
    while True:
        due = input("Due Date: ")
        try:
            due = parser.parse(due)
            due = due.date()
            if due >= datetime.now().date():
                due = due.strftime("%d/%m/%Y")  
                break
            else:
                print("Due date in the past!")
                continue
        except ValueError:
            print("Invalid date format!")
            continue
    # Set priority
    while True:
        prio = input("Priority(low, medium, high): ").strip().lower()
        if not prio in ["low", "medium", "high"]:
            print("Set priority as low, medium or high!")
            continue
        else:
            break
    time_added = datetime.now().isoformat()
    info = {"Task": task, "Due Date": due, "Priority": prio, "Status": "Not Done", "Time Added": time_added}
    tasks.append(info)


    with open("tasks.json", "w") as file:
        json.dump(tasks, file, indent=4)
    print("Task Added!")


def remove_task():
    print("\t\t||REMOVE TASK||")
    num = view_tasks()
    if num == 0:
        while True:
            try:
                ret = int(input("Select 1 to return back to main menu or select 5 to exit!"))
                if ret == 1:
                    main()
                    break
                elif ret == 5:
                    exit()
                else:
                    print("Select 1 or 5!")
                    continue
            except ValueError:
                print("Enter Valid option!")
    try:
        index = int(input("Choose a task to remove by number: "))
    except ValueError:
        print("Input valid number!")
        main()
    if not 1 <= index <= num:
        print("Invalid Index!")
        main()
    removed = tasks.pop(index - 1)

    deleted.append(removed)

    with open("removed_tasks.json", "w") as f:
        json.dump(deleted, f, indent=4)

    with open("tasks.json", "w") as file:
        json.dump(tasks, file, indent=4)

    print("Task removed!")


def view_tasks():
    if len(tasks) == 0:
        print("\t\t\t\t\tNo tasks")
        return 0
    i = 1
    for dic in tasks:
        task = dic["Task"]
        due = dic["Due Date"]
        prio = dic["Priority"]
        status = dic["Status"]
        print(f"\n\t\t{i}. {task}| {due} | {prio} | {status}")
        i += 1
    return len(tasks)


def mark_done():
    print("\t\t\t||MARK AS DONE||")
    num = view_tasks()
    if num == 0:
        while True:
            try:
                ret = int(input("Select 1 to return back to main menu or select 5 to exit!"))
                if ret == 1:
                    main()
                    break
                elif ret == 5:
                    exit()
                else:
                    print("Select 1 or 5!")
                    continue
            except ValueError:
                print("Enter Valid option!")
    while True:
        try:
            index = int(input("Choose task to mark as done by number: "))
            if 1 <= index <= num:
                break
            else:
                print("Invalid Option!")
                continue
        except ValueError:
            print("Input Valid Number!")
            continue
    if tasks[index - 1]["Status"] == "Done":
        print("Task completed already!")
    else:
        tasks[index - 1]["Status"] = "Done"
        with open("tasks.json", "w") as file:
            json.dump(tasks, file, indent=4)
        print(f"Task {index} completed!")


def sort():
    try:
        option = int(input("Sort by:\n1. Due Date\n2. Priority"))
        if option == 1:
            print("\t\t\tTasks sorted by Due Date:")
            sort_by_date = sorted(
                tasks, key=lambda x: datetime.strptime(x["Due Date"], "%d/%m/%Y")
            )
            i = 1
            for dic in sort_by_date:
                task = dic["Task"]
                due = dic["Due Date"]
                prio = dic["Priority"]
                status = dic["Status"]
                print(f"\n\t\t{i}. {task}| {due} | {prio} | {status}")
                i += 1

        elif option == 2:
            print("\t\t\tTasks sorted by priority:")
            priority_order = {"high": 3, "medium": 2, "low": 1}

            sort_by_prio = sorted(
                tasks, key=lambda x: priority_order[x["Priority"]], reverse=True
            )

            i = 1
            for dic in sort_by_prio:
                task = dic["Task"]
                due = dic["Due Date"]
                prio = dic["Priority"]
                status = dic["Status"]
                print(f"\n\t\t{i}. {task}| {due} | {prio} | {status}")
                i += 1

        else:
            print("Enter Valid option!")

    except ValueError:
        print("Enter Valid option")
        
def view_archived():
    if len(archived) == 0:
        print("\t\t\t\t\tNo archived tasks!")
        return 0
    i = 1
    print("\t\t\t|| ARCHIVED TASKS ||")
    for dic in archived:
        task = dic["Task"]
        due = dic["Due Date"]
        prio = dic["Priority"]
        status = dic["Status"]
        print(f"\n\t\t{i}. {task}| {due} | {prio} | {status}")
        i += 1
    return len(archived)


if __name__ == "__main__":
    main()
