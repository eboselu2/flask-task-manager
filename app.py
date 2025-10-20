from flask import Flask, render_template, request, redirect, url_for
from datetime import datetime
from dateutil import parser
import json
import os
import uuid

app = Flask(__name__)

TASKS_FILE = "tasks.json"
REMOVED_FILE = "removed_tasks.json"
ARCHIVED_FILE = "archived_tasks.json"

def _ensure_task_ids(items):
    """Ensure each task dict has a stable string id; return (updated_items, changed)."""
    changed = False
    for item in items:
        if "id" not in item:
            item["id"] = str(uuid.uuid4())
            changed = True
    return items, changed


def load_tasks():
    if not os.path.exists(TASKS_FILE):
        with open(TASKS_FILE, "w") as f:
            json.dump([], f)
    with open(TASKS_FILE, "r") as f:
        tasks = json.load(f)
    tasks, changed = _ensure_task_ids(tasks)
    if changed:
        save_tasks(tasks)
    return tasks

def save_tasks(tasks):
    with open(TASKS_FILE, "w") as f:
        json.dump(tasks, f, indent=4)

def load_removed():
    if not os.path.exists(REMOVED_FILE):
        with open(REMOVED_FILE, "w") as f:
            json.dump([], f)
    with open(REMOVED_FILE, "r") as f:
        removed = json.load(f)
    removed, changed = _ensure_task_ids(removed)
    if changed:
        save_removed(removed)
    return removed

def save_removed(removed):
    with open(REMOVED_FILE, "w") as f:
        json.dump(removed, f, indent=4)
        
def load_archived():
    if not os.path.exists(ARCHIVED_FILE):
        with open(ARCHIVED_FILE, "w") as f:
            json.dump([], f)
    with open(ARCHIVED_FILE, "r") as f:
        archived = json.load(f)
    archived, changed = _ensure_task_ids(archived)
    if changed:
        save_archived(archived)
    return archived

def save_archived(tasks):
    with open(ARCHIVED_FILE, "w") as f:
        json.dump(tasks, f, indent=4)

def archive_old_tasks():
    tasks = load_tasks()
    archived = load_archived()

    now = datetime.now()
    updated_tasks = []
    newly_archived = []

    for task in tasks:
        try:
            time_added = datetime.fromisoformat(task.get("Time Added", ""))
        except Exception:
            # If missing or invalid, keep the task unarchived
            updated_tasks.append(task)
            continue
        if (now - time_added).days > 30:
            newly_archived.append(task)
        else:
            updated_tasks.append(task)

    if newly_archived:
        archived.extend(newly_archived)
        save_archived(archived)
        save_tasks(updated_tasks)


def _find_task_index_by_id(items, task_id):
    for idx, item in enumerate(items):
        if item.get("id") == task_id:
            return idx
    return -1

@app.route("/", methods=["GET", "POST"])
def index():
    # Archive old tasks on each visit to keep lists tidy
    archive_old_tasks()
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
                "id": str(uuid.uuid4()),
                "Task": task,
                "Due Date": due_date,
                "Priority": priority,
                "Status": "Not Done",
                "Time Added": datetime.now().isoformat()
            })
            save_tasks(tasks)
            return redirect(url_for("index"))


    return render_template("index.html", tasks=tasks)

@app.route("/mark/<task_id>")
def mark_done(task_id):
    tasks = load_tasks()
    idx = _find_task_index_by_id(tasks, task_id)
    if idx != -1:
        tasks[idx]["Status"] = "Done"
        save_tasks(tasks)
    return redirect(url_for("index"))

@app.route("/remove/<task_id>")
def remove(task_id):
    tasks = load_tasks()
    removed = load_removed()
    idx = _find_task_index_by_id(tasks, task_id)
    if idx != -1:
        removed.append(tasks.pop(idx))
        save_tasks(tasks)
        save_removed(removed)
    return redirect(url_for("index"))

@app.route("/sort/<by>")
def sort_tasks(by):
    tasks = load_tasks()
    if by == "due":
        tasks.sort(key=lambda x: datetime.strptime(x["Due Date"], "%d/%m/%Y"))
    elif by == "priority":
        priority_map = {"high": 3, "medium": 2, "low": 1}
        tasks.sort(key=lambda x: priority_map.get(x["Priority"], 0), reverse=True)
    return render_template("index.html", tasks=tasks)

@app.route("/edit/<task_id>", methods=["GET", "POST"])
def edit_task(task_id):
    tasks = load_tasks()
    idx = _find_task_index_by_id(tasks, task_id)
    if idx == -1:
        return "Task not found", 404

    task = tasks[idx]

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
        return redirect(url_for("index"))

    return render_template("edit.html", task=task, task_id=task_id)

@app.route('/deleted')
def view_deleted():
    deleted = load_removed()
    return render_template("deleted.html", deleted_tasks=deleted)

@app.route('/archived')
def view_archived():
    archived = load_archived()
    return render_template("archived.html", archived_tasks=archived)


@app.route('/restore/<task_id>')
def restore_task(task_id):
    removed = load_removed()
    tasks = load_tasks()
    idx = _find_task_index_by_id(removed, task_id)
    if idx != -1:
        restored = removed.pop(idx)
        # Reset status when restoring from trash
        restored["Status"] = restored.get("Status", "Not Done")
        tasks.append(restored)
        save_removed(removed)
        save_tasks(tasks)
    return redirect(url_for('view_deleted'))


@app.route('/trash/empty', methods=["POST"]) 
def empty_trash():
    # Empty deleted items
    save_removed([])
    return redirect(url_for('view_deleted'))


if __name__ == "__main__":
    app.run(debug=True)
