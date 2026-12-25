from flask import Flask, render_template, request, redirect, session
import random

app = Flask(__name__)
app.secret_key = "secret123"

# ---------------- TASKS ----------------
tasks = [
    {"title": "Develop API Integration", "status": "Pending", "priority": "High", "date": "25-Apr", "assigned": "Not Assigned"},
    {"title": "Frontend Development", "status": "Pending", "priority": "Medium", "date": "26-Apr", "assigned": "Not Assigned"},
    {"title": "Database Optimization", "status": "Pending", "priority": "High", "date": "27-Apr", "assigned": "Not Assigned"},
    {"title": "Testing Module", "status": "Pending", "priority": "Low", "date": "28-Apr", "assigned": "Not Assigned"}
]

# ---------------- EMPLOYEES ----------------
employees = [
    {"name": "Ramesh Kumar", "skill": "Backend", "availability": "Busy"},
    {"name": "Priya Sharma", "skill": "Backend", "availability": "Available"},
    {"name": "Arjun Verma", "skill": "Database", "availability": "Available"},
    {"name": "Sneha Reddy", "skill": "Testing", "availability": "Available"}
]

# ---------------- USERS (SYNCED DEFAULT) ----------------
registered_users = [
    {"name": "Ramesh Kumar", "email": "ramesh@gmail.com", "password": "123", "role": "employee", "skill": "Backend"},
    {"name": "Priya Sharma", "email": "priya@gmail.com", "password": "123", "role": "employee", "skill": "Backend"},
    {"name": "Arjun Verma", "email": "arjun@gmail.com", "password": "123", "role": "employee", "skill": "Database"},
    {"name": "Sneha Reddy", "email": "sneha@gmail.com", "password": "123", "role": "employee", "skill": "Testing"}
]

# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")
        role = request.form.get("role")
        skill = request.form.get("skill")

        if any(user["email"] == email for user in registered_users):
            return render_template("register.html", error="Email already registered!")

        if password != confirm_password:
            return render_template("register.html", error="Passwords do not match!")

        registered_users.append({
            "name": name,
            "email": email,
            "password": password,
            "role": role,
            "skill": skill if skill else "Not specified"
        })

        return redirect("/login")

    return render_template("register.html")

# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        user = next((u for u in registered_users if u["email"] == email and u["password"] == password), None)

        if user:
            session["user"] = user

            if user["role"] == "manager":
                return redirect("/manager")
            else:
                return redirect("/employee")
        else:
            return render_template("login.html", error="Invalid email or password!")

    return render_template("login.html")

# ---------------- HOME ----------------
@app.route("/")
def home():
    return redirect("/login")

# ---------------- MANAGER DASHBOARD ----------------
@app.route("/manager")
def manager():
    total = len(tasks)
    completed = len([t for t in tasks if t["status"] == "Completed"])
    pending = total - completed
    productivity = int((completed / total) * 100) if total > 0 else 0

    return render_template("manager_dashboard.html", tasks=tasks, completed=completed, pending=pending, productivity=productivity)

# ---------------- MANAGER TASKS ----------------
@app.route("/manager/tasks")
def manager_tasks():
    selected_priority = request.args.get("priority")

    if selected_priority:
        filtered_tasks = [t for t in tasks if t["priority"] == selected_priority]
    else:
        filtered_tasks = tasks

    return render_template("manager_tasks.html", tasks=filtered_tasks, selected_priority=selected_priority)

# ---------------- ADD TASK ----------------
@app.route("/manager/add-task", methods=["GET", "POST"])
def add_task():
    if request.method == "POST":
        tasks.append({
            "title": request.form["title"],
            "priority": request.form["priority"],
            "date": request.form["date"],
            "status": "Pending",
            "assigned": "Not Assigned"
        })
        return redirect("/manager/tasks")

    return render_template("add_task.html")

# ---------------- DELETE ----------------
@app.route("/delete/<int:index>")
def delete_task(index):
    tasks.pop(index)
    return redirect("/manager/tasks")

# ---------------- UPDATE ----------------
@app.route("/update/<int:index>")
def update_task(index):
    tasks[index]["status"] = "Completed"
    return redirect("/manager/tasks")

# ---------------- UNDO ----------------
@app.route("/undo/<int:index>")
def undo_task(index):
    tasks[index]["status"] = "Pending"
    return redirect("/manager/tasks")

# ---------------- EDIT ----------------
@app.route("/edit/<int:index>", methods=["GET", "POST"])
def edit_task(index):
    if request.method == "POST":
        tasks[index]["title"] = request.form["title"]
        tasks[index]["priority"] = request.form["priority"]
        tasks[index]["date"] = request.form["date"]
        return redirect("/manager/tasks")

    return render_template("edit_task.html", task=tasks[index], index=index)

# ---------------- ANALYTICS ----------------
@app.route("/manager/analytics")
def analytics():
    total = len(tasks)
    completed = len([t for t in tasks if t["status"] == "Completed"])
    pending = total - completed
    productivity = int((completed / total) * 100) if total > 0 else 0

    high = len([t for t in tasks if t["priority"] == "High"])
    medium = len([t for t in tasks if t["priority"] == "Medium"])
    low = len([t for t in tasks if t["priority"] == "Low"])

    backend = frontend = database = testing = 0

    for t in tasks:
        emp = next((e for e in employees if e["name"] == t["assigned"]), None)
        if emp:
            if emp["skill"] == "Backend": backend += 1
            elif emp["skill"] == "Frontend": frontend += 1
            elif emp["skill"] == "Database": database += 1
            elif emp["skill"] == "Testing": testing += 1

    return render_template("manager_analytics.html",
        total=total, completed=completed, pending=pending,
        productivity=productivity, high=high, medium=medium, low=low,
        backend=backend, frontend=frontend, database=database, testing=testing)

# ---------------- AI ----------------
def find_best_employee(task):
    best = None
    best_score = -1

    for emp in employees:
        score = 0
        if emp["availability"] == "Available":
            score += 50
        if emp["skill"].lower() in task["title"].lower():
            score += 30
        score += random.randint(0, 10)

        if score > best_score:
            best_score = score
            best = emp

    return best, min(95, max(60, best_score))

# ---------------- INTELLIGENCE ----------------
@app.route("/manager/intelligence", methods=["GET", "POST"])
def intelligence():
    selected_index = int(request.values.get("task_index", 0))
    task = tasks[selected_index]

    suggested, confidence = find_best_employee(task)

    if request.method == "POST":
        emp = request.form.get("employee")
        task["assigned"] = emp if emp and emp != "AI" else suggested["name"]
        return redirect(f"/manager/intelligence?task_index={selected_index}")

    return render_template("manager_intelligence.html",
        tasks=tasks, employees=employees, task=task,
        suggested=suggested, confidence=confidence, selected_index=selected_index)

# ---------------- TEAM ----------------
@app.route("/manager/team")
def manager_team():
    team_data = []

    for emp in employees:
        assigned_tasks = [t for t in tasks if t["assigned"] == emp["name"]]
        team_data.append({
            "name": emp["name"],
            "skill": emp["skill"],
            "availability": emp["availability"],
            "workload": len(assigned_tasks),
            "assigned_tasks": assigned_tasks
        })

    return render_template("manager_team.html", team=team_data)

# ---------------- ADD EMPLOYEE ----------------
@app.route("/manager/add-employee", methods=["GET", "POST"])
def add_employee():
    if request.method == "POST":
        employees.append({
            "name": request.form["name"],
            "skill": request.form["skill"],
            "availability": request.form["availability"]
        })
        return redirect("/manager/team")

    return render_template("add_employee.html")

# ---------------- REGISTERED USERS ----------------
@app.route("/registered-users")
def registered_users_page():
    return render_template("registered_users.html", users=registered_users)

# ---------------- EMPLOYEE ----------------
@app.route("/employee")
def employee():
    return render_template("employee_dashboard.html", tasks=tasks)

@app.route("/employee/tasks")
def employee_tasks():
    return render_template("employee_tasks.html", tasks=tasks)

@app.route("/employee/update/<int:index>")
def employee_update(index):
    tasks[index]["status"] = "Completed"
    return redirect("/employee/tasks")

@app.route("/employee/undo/<int:index>")
def employee_undo(index):
    tasks[index]["status"] = "Pending"
    return redirect("/employee/tasks")

@app.route("/employee/profile")
def employee_profile():

    user = session.get("user")

    total = len(tasks)
    completed = len([t for t in tasks if t["status"] == "Completed"])
    percent = int((completed / total) * 100) if total > 0 else 0

    return render_template(
        "employee_profile.html",
        user=user,
        total=total,
        completed=completed,
        percent=percent
    )

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)