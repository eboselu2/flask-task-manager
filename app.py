from flask import Flask, render_template, request, redirect
from datetime import datetime
from dateutil import parser
import json
import os

app = Flask(__name__)

TASKS_FILE = "tasks.json"
REMOVED_FILE = "removed_tasks.json"
ARCHIVED_FILE = "archived_tasks.json"

def load_tasks():
    if not os.path.exists(TASKS_FILE):
        with open(TASKS_FILE, "w") as f:
            json.dump([], f)
    with open(TASKS_FILE, "r") as f:
        return json.load(f)

def save_tasks(tasks):
    with open(TASKS_FILE, "w") as f:
        json.dump(tasks, f, indent=4)

def load_removed():
    if not os.path.exists(REMOVED_FILE):
        with open(REMOVED_FILE, "w") as f:
            json.dump([], f)
    with open(REMOVED_FILE, "r") as f:
        return json.load(f)

def save_removed(removed):
    with open(REMOVED_FILE, "w") as f:
        json.dump(removed, f, indent=4)
        
def load_archived():
    if not os.path.exists(ARCHIVED_FILE):
        with open(ARCHIVED_FILE, "w") as f:
            json.dump([], f)
    with open(ARCHIVED_FILE, "r") as f:
        return json.load(f)

def save_archived(tasks):
    with open(ARCHIVED_FILE, "w") as f:
        json.dump(tasks, f, indent=4)

def archive_old_tasks():
    tasks = load_tasks()
    archived = load_archived()

    updated_tasks = []
    now = datetime.now()

    for i, task in enumerate(tasks):
        time_added = datetime.fromisoformat(task["Time Added"])
        if (now - time_added).days > 30:
            archived.append(task)
            del tasks[i]
        else:
            updated_tasks.append(task)

    if len(updated_tasks) != len(tasks):
        save_archived(archived)
        save_tasks(updated_tasks)

@app.route("/", methods=["GET", "POST"])
def index():
    tasks = load_tasks()

    if request.method == "POST":
        task = request.form["task"].strip().capitalize()
        due_date = request.form["due_date"]
        priority = request.form["priority"]

    
        try:
            parsed_date = parser.parse(due_date)
            due_date = parsed_date.strftime("%d/%m/%Y")
        except ValueError:
            return "❌ Invalid date format!", 400

        if task and due_date and priority:
            tasks.append({
                "Task": task,
                "Due Date": due_date,
                "Priority": priority,
                "Status": "Not Done",
                "Time Added": datetime.now().isoformat()
            })
            save_tasks(tasks)
            return redirect("/")


    return render_template("index.html", tasks=tasks)

@app.route("/mark/<int:index>")
def mark_done(index):
    tasks = load_tasks()
    if 0 <= index < len(tasks):
        tasks[index]["Status"] = "Done"
    save_tasks(tasks)
    return redirect("/")

@app.route("/remove/<int:index>")
def remove(index):
    tasks = load_tasks()
    removed = load_removed()

    if 0 <= index < len(tasks):
        removed.append(tasks.pop(index))
        save_tasks(tasks)
        save_removed(removed)
    return redirect("/")

@app.route("/sort/<by>")
def sort_tasks(by):
    tasks = load_tasks()
    if by == "due":
        tasks.sort(key=lambda x: datetime.strptime(x["Due Date"], "%d/%m/%Y"))
    elif by == "priority":
        priority_map = {"high": 3, "medium": 2, "low": 1}
        tasks.sort(key=lambda x: priority_map.get(x["Priority"], 0), reverse=True)
    return render_template("index.html", tasks=tasks)

@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id):
    tasks = load_tasks()
    if task_id < 0 or task_id >= len(tasks):
        return "Task not found", 404

    task = tasks[task_id]

    if request.method == "POST":
        task["Task"] = request.form["task"].strip().capitalize()
        task["Priority"] = request.form["priority"]

        # Flexible date parsing
        try:
            parsed = parser.parse(request.form["due_date"])
            task["Due Date"] = parsed.strftime("%d/%m/%Y")
        except ValueError:
            return "❌ Invalid date format!", 400

        save_tasks(tasks)
        return redirect("/")

    return render_template("edit.html", task=task, task_id=task_id)

@app.route('/deleted')
def view_deleted():
    deleted = load_removed()
    return render_template("deleted.html", deleted_tasks=deleted)

@app.route('/archived')
def view_archived():
    archived = load_archived()
    return render_template("archived.html", archived_tasks=archived)


if __name__ == "__main__":
    app.run(debug=True)
