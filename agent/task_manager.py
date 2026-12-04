import uuid
import json

def add_task(task, due_date=None):
    try:
        with open("tasks.json", "r") as file:
            tasks = json.load(file)
    except FileNotFoundError:
        tasks = []
    task_id = str(uuid.uuid4())
    tasks.append({"id": task_id,"task": task,"due_date": due_date, "status": "pending"})
    with open("tasks.json", "w") as file:
        json.dump(tasks, file, indent=4)
    return f"Task with ID {task_id} added successfully"

def get_tasks():
    try:
        with open("tasks.json", "r") as file:
            tasks = json.load(file)
    except FileNotFoundError:
        return []
    return tasks

def delete_task(task_id):
    try:
        with open("tasks.json", "r") as file:
            tasks = json.load(file)
    except FileNotFoundError:
        return []
    updated_tasks = [t for t in tasks if t["id"] != task_id]
    if len(tasks) == len(updated_tasks):
        return f"Task with {task_id} not found. Please provide a valid Task ID"
    else:
        with open("tasks.json", "w") as file:   
            json.dump(updated_tasks, file, indent=4)
    return f"Task with ID {task_id} deleted successfully"

