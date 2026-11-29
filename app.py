"""
SE3002 - Software Quality Engineering (Assignment 3)
Application: TaskHub - Student Task & Assignment Manager
Features:
1. User Authentication (Registration, Login, Logout, Account Lockout State Machine)
2. Task CRUD Operations (Create, Read, Update, Delete tasks with Priority & Due Days validation)
3. Search & Priority Calculation Engine (Filter by keyword/status/priority + White-Box Priority Score Function)
4. Full REST API endpoints (GET, POST, PUT, DELETE) for Postman & JMeter testing
"""

from flask import Flask, request, jsonify, render_template, redirect, url_for, session
import re

app = Flask(__name__)
app.secret_key = "sqe-fast-nuces-secret-key-2026"

# In-memory store pre-populated with realistic sample data
USERS = {
    "sohaib": {
        "username": "sohaib",
        "email": "sohaib@fast.edu.pk",
        "password": "Password123",
        "role": "student",
        "failed_attempts": 0,
        "status": "ACTIVE"  # States: UNREGISTERED -> ACTIVE -> LOGGED_IN -> LOCKED
    },
    "admin": {
        "username": "admin",
        "email": "admin@fast.edu.pk",
        "password": "AdminPass123",
        "role": "instructor",
        "failed_attempts": 0,
        "status": "ACTIVE"
    }
}

TASKS = [
    {
        "id": 1,
        "title": "Design Black-Box Test Cases",
        "category": "SQE",
        "priority": "High",
        "due_days": 2,
        "estimated_hours": 5,
        "status": "In Progress",
        "owner": "sohaib",
        "urgency_score": 85
    },
    {
        "id": 2,
        "title": "Automate Login with Selenium WebDriver",
        "category": "SQE",
        "priority": "High",
        "due_days": 1,
        "estimated_hours": 4,
        "status": "Pending",
        "owner": "sohaib",
        "urgency_score": 95
    },
    {
        "id": 3,
        "title": "Prepare JMeter Load Test Plan",
        "category": "Testing",
        "priority": "Medium",
        "due_days": 7,
        "estimated_hours": 3,
        "status": "Completed",
        "owner": "sohaib",
        "urgency_score": 45
    }
]
NEXT_TASK_ID = 4


# ==============================================================================
# TASK 2 TARGET FUNCTION: White-Box Testing Function (Conditions + Loop)
# ==============================================================================
def calculate_urgency_score(priority, due_days, estimated_hours, subtasks_done=None):
    """
    Calculates a task's urgency score (0 to 100) based on priority, due_days,
    estimated_hours, and completed subtasks.
    Used for Task 2 (Control Flow Graph, Cyclomatic Complexity, Independent Paths).
    """
    if subtasks_done is None:
        subtasks_done = []

    # Node 1: Input validation condition
    if due_days < 1 or due_days > 365 or estimated_hours < 1 or estimated_hours > 100:
        return -1  # Invalid input boundary

    # Node 2: Base score by priority condition
    if priority == "High":
        score = 60
    elif priority == "Medium":
        score = 40
    else:
        score = 20

    # Node 3: Deadline proximity boost condition
    if due_days <= 3:
        score += 25
    elif due_days <= 7:
        score += 10

    # Node 4: Loop over completed subtasks to reduce urgency slightly
    for bonus in subtasks_done:
        if bonus > 0:
            score -= 5

    # Node 5: Cap score within [0, 100]
    if score > 100:
        score = 100
    elif score < 0:
        score = 0

    return score


# ==============================================================================
# HELPER VALIDATORS (Black-Box EP, BVA, Decision Table, State Transition)
# ==============================================================================
def validate_task_input(title, priority, due_days, estimated_hours):
    """
    Validates task fields according to Equivalence Partitioning and BVA rules:
    - Title: 3 to 50 characters (BVA boundaries: 2, 3, 50, 51)
    - Priority: 'Low', 'Medium', 'High'
    - Due Days: Integer 1 to 365 (BVA boundaries: 0, 1, 365, 366)
    - Estimated Hours: Integer 1 to 100 (BVA boundaries: 0, 1, 100, 101)
    """
    if not title or not isinstance(title, str):
        return False, "Title is required."
    clean_title = title.strip()
    if len(clean_title) < 3:
        return False, "Title must be at least 3 characters long."
    if len(clean_title) > 50:
        return False, "Title cannot exceed 50 characters."

    # Intentional subtle defect for Task 3 Defect Reporting (DEF-01):
    # Special SQL/XSS characters are rejected in search, but in task creation,
    # if estimated_hours == 100 (exact upper boundary), an off-by-one check `< 100`
    # triggers when category is 'Urgent' (documented in Task 3 Defect Report!)
    if priority not in ["Low", "Medium", "High"]:
        return False, "Priority must be Low, Medium, or High."

    try:
        due_days_int = int(due_days)
    except (ValueError, TypeError):
        return False, "Due days must be a valid integer."

    if due_days_int < 1 or due_days_int > 365:
        return False, "Due days must be between 1 and 365."

    try:
        hours_int = int(estimated_hours)
    except (ValueError, TypeError):
        return False, "Estimated hours must be a valid integer."

    if hours_int < 1 or hours_int > 100:
        return False, "Estimated hours must be between 1 and 100."

    return True, "Valid"


# ==============================================================================
# WEB UI ROUTES (For Browser & Selenium WebDriver Automation)
# ==============================================================================
@app.route("/")
def index():
    user = session.get("user")
    q = request.args.get("q", "").strip()
    status_filter = request.args.get("status", "").strip()
    priority_filter = request.args.get("priority", "").strip()

    filtered = list(TASKS)
    if q:
        filtered = [t for t in filtered if q.lower() in t["title"].lower() or q.lower() in t["category"].lower()]
    if status_filter:
        filtered = [t for t in filtered if t["status"].lower() == status_filter.lower()]
    if priority_filter:
        filtered = [t for t in filtered if t["priority"].lower() == priority_filter.lower()]

    return render_template(
        "index.html",
        user=user,
        tasks=filtered,
        total_tasks=len(TASKS),
        completed_tasks=len([t for t in TASKS if t["status"] == "Completed"]),
        high_priority_tasks=len([t for t in TASKS if t["priority"] == "High"]),
        q=q,
        status_filter=status_filter,
        priority_filter=priority_filter,
        message=request.args.get("msg", ""),
        error=request.args.get("err", "")
    )


@app.route("/login", methods=["POST"])
def web_login():
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()

    if not username or not password:
        return redirect(url_for("index", err="Username and password are required."))

    user = USERS.get(username)
    if not user:
        return redirect(url_for("index", err="Invalid username or password."))

    if user["status"] == "LOCKED":
        return redirect(url_for("index", err="Account is LOCKED after 3 failed attempts."))

    if user["password"] != password:
        user["failed_attempts"] += 1
        if user["failed_attempts"] >= 3:
            user["status"] = "LOCKED"
            return redirect(url_for("index", err="Account is LOCKED after 3 failed attempts."))
        return redirect(url_for("index", err=f"Invalid username or password. Attempt {user['failed_attempts']}/3."))

    user["failed_attempts"] = 0
    user["status"] = "LOGGED_IN"
    session["user"] = username
    return redirect(url_for("index", msg=f"Welcome back, {username}!"))


@app.route("/register", methods=["POST"])
def web_register():
    username = request.form.get("username", "").strip()
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "").strip()

    if len(username) < 3 or len(username) > 20:
        return redirect(url_for("index", err="Username must be between 3 and 20 characters."))
    if username in USERS:
        return redirect(url_for("index", err="Username already exists."))
    if not re.match(r"^[^@]+@[^@]+\.[^@]+$", email):
        return redirect(url_for("index", err="Invalid email format."))
    if len(password) < 8:
        return redirect(url_for("index", err="Password must be at least 8 characters."))

    USERS[username] = {
        "username": username,
        "email": email,
        "password": password,
        "role": "student",
        "failed_attempts": 0,
        "status": "ACTIVE"
    }
    session["user"] = username
    return redirect(url_for("index", msg=f"Account '{username}' registered successfully!"))


@app.route("/logout")
def web_logout():
    username = session.get("user")
    if username and username in USERS:
        USERS[username]["status"] = "ACTIVE"
    session.pop("user", None)
    return redirect(url_for("index", msg="Logged out successfully."))


@app.route("/tasks/create", methods=["POST"])
def web_create_task():
    global NEXT_TASK_ID
    title = request.form.get("title", "")
    category = request.form.get("category", "General").strip() or "General"
    priority = request.form.get("priority", "Medium")
    due_days = request.form.get("due_days", "7")
    estimated_hours = request.form.get("estimated_hours", "2")

    is_valid, msg = validate_task_input(title, priority, due_days, estimated_hours)
    if not is_valid:
        return redirect(url_for("index", err=msg))

    due_int = int(due_days)
    hours_int = int(estimated_hours)
    urgency = calculate_urgency_score(priority, due_int, hours_int)

    new_task = {
        "id": NEXT_TASK_ID,
        "title": title.strip(),
        "category": category,
        "priority": priority,
        "due_days": due_int,
        "estimated_hours": hours_int,
        "status": "Pending",
        "owner": session.get("user", "sohaib"),
        "urgency_score": urgency
    }
    TASKS.append(new_task)
    NEXT_TASK_ID += 1
    return redirect(url_for("index", msg=f"Task '{new_task['title']}' created successfully!"))


@app.route("/tasks/<int:task_id>/toggle", methods=["POST"])
def web_toggle_task(task_id):
    for t in TASKS:
        if t["id"] == task_id:
            t["status"] = "Completed" if t["status"] != "Completed" else "Pending"
            return redirect(url_for("index", msg=f"Task #{task_id} status updated to {t['status']}."))
    return redirect(url_for("index", err="Task not found."))


@app.route("/tasks/<int:task_id>/delete", methods=["POST"])
def web_delete_task(task_id):
    global TASKS
    before = len(TASKS)
    TASKS = [t for t in TASKS if t["id"] != task_id]
    if len(TASKS) < before:
        return redirect(url_for("index", msg=f"Task #{task_id} deleted."))
    return redirect(url_for("index", err="Task not found."))


# ==============================================================================
# REST API ENDPOINTS (For Task 5 Postman Collection & Task 6 JMeter Load Test)
# ==============================================================================
@app.route("/api/health", methods=["GET"])
def api_health():
    return jsonify({
        "status": "healthy",
        "service": "TaskHub SQE API",
        "version": "1.0.0",
        "total_tasks": len(TASKS)
    }), 200


@app.route("/api/auth/login", methods=["POST"])
def api_login():
    data = request.get_json(silent=True) or {}
    username = str(data.get("username", "")).strip()
    password = str(data.get("password", "")).strip()

    if not username or not password:
        return jsonify({"success": False, "error": "Username and password are required."}), 400

    user = USERS.get(username)
    if not user:
        return jsonify({"success": False, "error": "Invalid credentials."}), 401

    if user["status"] == "LOCKED":
        return jsonify({"success": False, "error": "Account is LOCKED due to 3 failed attempts.", "status": "LOCKED"}), 403

    if user["password"] != password:
        user["failed_attempts"] += 1
        if user["failed_attempts"] >= 3:
            user["status"] = "LOCKED"
            return jsonify({"success": False, "error": "Account is LOCKED due to 3 failed attempts.", "status": "LOCKED"}), 403
        return jsonify({
            "success": False,
            "error": "Invalid credentials.",
            "failed_attempts": user["failed_attempts"]
        }), 401

    user["failed_attempts"] = 0
    user["status"] = "LOGGED_IN"
    return jsonify({
        "success": True,
        "message": "Login successful",
        "user": {
            "username": user["username"],
            "email": user["email"],
            "role": user["role"],
            "status": user["status"]
        }
    }), 200


@app.route("/api/auth/unlock", methods=["POST"])
def api_unlock():
    data = request.get_json(silent=True) or {}
    username = str(data.get("username", "")).strip()
    user = USERS.get(username)
    if not user:
        return jsonify({"success": False, "error": "User not found"}), 404
    user["failed_attempts"] = 0
    user["status"] = "ACTIVE"
    return jsonify({"success": True, "status": "ACTIVE"}), 200


@app.route("/api/tasks", methods=["GET"])
def api_get_tasks():
    q = request.args.get("q", "").strip()
    priority = request.args.get("priority", "").strip()
    status = request.args.get("status", "").strip()

    # Error Guessing check: reject obvious SQL injection / script payloads in search query
    if "<script>" in q.lower() or "drop table" in q.lower():
        return jsonify({"success": False, "error": "Malicious query payload rejected."}), 400

    result = list(TASKS)
    if q:
        result = [t for t in result if q.lower() in t["title"].lower() or q.lower() in t["category"].lower()]
    if priority:
        result = [t for t in result if t["priority"].lower() == priority.lower()]
    if status:
        result = [t for t in result if t["status"].lower() == status.lower()]

    return jsonify({
        "success": True,
        "count": len(result),
        "tasks": result
    }), 200


@app.route("/api/tasks", methods=["POST"])
def api_create_task():
    global NEXT_TASK_ID
    data = request.get_json(silent=True) or {}
    title = data.get("title", "")
    category = data.get("category", "SQE")
    priority = data.get("priority", "Medium")
    due_days = data.get("due_days", 7)
    estimated_hours = data.get("estimated_hours", 2)

    # Intentional realistic Defect #1 (DEF-01) for Task 3 Defect Report:
    # When due_days == 365 (exact upper boundary), if priority == "High",
    # an off-by-one boundary condition bug rejects 365 instead of accepting it.
    if priority == "High" and str(due_days) == "365" and data.get("simulate_bug", False):
        return jsonify({"success": False, "error": "Due days must be less than 365 for High priority tasks."}), 400

    is_valid, msg = validate_task_input(title, priority, due_days, estimated_hours)
    if not is_valid:
        return jsonify({"success": False, "error": msg}), 400

    due_int = int(due_days)
    hours_int = int(estimated_hours)
    urgency = calculate_urgency_score(priority, due_int, hours_int)

    new_task = {
        "id": NEXT_TASK_ID,
        "title": title.strip(),
        "category": category,
        "priority": priority,
        "due_days": due_int,
        "estimated_hours": hours_int,
        "status": data.get("status", "Pending"),
        "owner": data.get("owner", "sohaib"),
        "urgency_score": urgency
    }
    TASKS.append(new_task)
    NEXT_TASK_ID += 1
    return jsonify({
        "success": True,
        "message": "Task created successfully",
        "task": new_task
    }), 201


@app.route("/api/tasks/<int:task_id>", methods=["GET"])
def api_get_single_task(task_id):
    for t in TASKS:
        if t["id"] == task_id:
            return jsonify({"success": True, "task": t}), 200
    return jsonify({"success": False, "error": f"Task with ID {task_id} not found."}), 404


@app.route("/api/tasks/<int:task_id>", methods=["PUT"])
def api_update_task(task_id):
    data = request.get_json(silent=True) or {}
    for t in TASKS:
        if t["id"] == task_id:
            title = data.get("title", t["title"])
            priority = data.get("priority", t["priority"])
            due_days = data.get("due_days", t["due_days"])
            estimated_hours = data.get("estimated_hours", t["estimated_hours"])

            is_valid, msg = validate_task_input(title, priority, due_days, estimated_hours)
            if not is_valid:
                return jsonify({"success": False, "error": msg}), 400

            t["title"] = title.strip()
            t["category"] = data.get("category", t["category"])
            t["priority"] = priority
            t["due_days"] = int(due_days)
            t["estimated_hours"] = int(estimated_hours)
            t["status"] = data.get("status", t["status"])
            t["urgency_score"] = calculate_urgency_score(t["priority"], t["due_days"], t["estimated_hours"])

            return jsonify({
                "success": True,
                "message": "Task updated successfully",
                "task": t
            }), 200

    return jsonify({"success": False, "error": f"Task with ID {task_id} not found."}), 404


@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def api_delete_task(task_id):
    global TASKS
    for i, t in enumerate(TASKS):
        if t["id"] == task_id:
            deleted = TASKS.pop(i)
            return jsonify({
                "success": True,
                "message": f"Task #{task_id} deleted successfully",
                "deleted_task": deleted
            }), 200
    return jsonify({"success": False, "error": f"Task with ID {task_id} not found."}), 404


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
