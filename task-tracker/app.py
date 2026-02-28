from flask import Flask, render_template, request, jsonify
import json
import os

app = Flask(__name__)

# Task data file
TASKS_FILE = 'tasks.json'

# Load tasks from file
def load_tasks():
    if os.path.exists(TASKS_FILE):
        with open(TASKS_FILE, 'r') as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []
    else:
        return []

# Save tasks to file
def save_tasks(tasks):
    with open(TASKS_FILE, 'w') as f:
        json.dump(tasks, f, indent=4)


# Initialize tasks
tasks = load_tasks()


@app.route('/')
def index():
    return render_template('index.html', tasks=tasks)


@app.route('/tasks', methods=['GET', 'POST'])
def handle_tasks():
    global tasks
    if request.method == 'GET':
        return jsonify(tasks)
    elif request.method == 'POST':
        new_task = request.form.to_dict()
        new_task['id'] = len(tasks) + 1  # Simple ID generation
        tasks.append(new_task)
        save_tasks(tasks)
        return jsonify(new_task), 201


@app.route('/tasks/<int:task_id>', methods=['GET', 'PUT', 'DELETE'])
def handle_task(task_id):
    global tasks
    task = next((task for task in tasks if task['id'] == task_id), None)
    if task is None:
        return jsonify({'message': 'Task not found'}), 404

    if request.method == 'GET':
        return jsonify(task)
    elif request.method == 'PUT':
        updated_task = request.form.to_dict()
        updated_task['id'] = task_id
        index = tasks.index(task)
        tasks[index] = updated_task
        save_tasks(tasks)
        return jsonify(updated_task)
    elif request.method == 'DELETE':
        tasks = [task for task in tasks if task['id'] != task_id]
        save_tasks(tasks)
        return jsonify({'message': 'Task deleted'})


if __name__ == '__main__':
    app.run(debug=True)
