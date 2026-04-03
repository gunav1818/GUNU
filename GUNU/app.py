import os
from datetime import UTC, datetime

from bson import ObjectId
from bson.errors import InvalidId
from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, url_for
from pymongo import MongoClient
from pymongo.errors import PyMongoError, ServerSelectionTimeoutError

try:
    import mongomock
except ImportError:
    mongomock = None


load_dotenv()

PRIORITY_ORDER = {"high": 0, "medium": 1, "low": 2}
VALID_PRIORITIES = set(PRIORITY_ORDER)
VALID_CATEGORIES = {"Work", "Personal", "Study", "Health", "Finance", "Home"}


def ensure_utc(value):
    if not isinstance(value, datetime):
        return None

    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)

    return value.astimezone(UTC)


def parse_due_date(value: str | None):
    if not value:
        return None

    try:
        return datetime.strptime(value, "%Y-%m-%d").replace(tzinfo=UTC)
    except ValueError:
        return None


def format_due_date(value):
    value = ensure_utc(value)
    if not value:
        return ""

    return value.strftime("%Y-%m-%d")


def normalize_todo(todo: dict) -> dict:
    created_at = ensure_utc(todo.get("created_at"))
    due_date = ensure_utc(todo.get("due_date"))
    now_date = datetime.now(UTC).date()

    todo["title"] = todo.get("title", "Untitled task")
    todo["description"] = todo.get("description", "")
    todo["category"] = todo.get("category", "Personal")
    todo["priority"] = todo.get("priority", "medium")
    todo["completed"] = bool(todo.get("completed", False))
    todo["created_at_display"] = (
        created_at.strftime("%d %b %Y, %I:%M %p") if created_at else "Unknown"
    )
    todo["due_date_value"] = format_due_date(due_date)
    todo["due_date_display"] = (
        due_date.strftime("%d %b %Y") if due_date else "No deadline"
    )
    todo["is_overdue"] = (
        due_date is not None
        and not todo["completed"]
        and due_date.date() < now_date
    )
    return todo


def get_redirect_target():
    next_url = request.form.get("next", "").strip()
    if next_url and next_url.startswith("/"):
        return next_url
    return url_for("index")


def build_filters(args):
    search_term = args.get("q", "").strip()
    status_filter = args.get("status", "all")
    priority_filter = args.get("priority", "all")
    category_filter = args.get("category", "all")
    return search_term, status_filter, priority_filter, category_filter


def apply_filters(todo_items, search_term, status_filter, priority_filter, category_filter):
    filtered = todo_items

    if search_term:
        needle = search_term.casefold()
        filtered = [
            todo for todo in filtered
            if needle in todo["title"].casefold()
            or needle in todo["description"].casefold()
            or needle in todo["category"].casefold()
        ]

    if status_filter == "active":
        filtered = [todo for todo in filtered if not todo["completed"]]
    elif status_filter == "completed":
        filtered = [todo for todo in filtered if todo["completed"]]
    elif status_filter == "overdue":
        filtered = [todo for todo in filtered if todo["is_overdue"]]

    if priority_filter in VALID_PRIORITIES:
        filtered = [todo for todo in filtered if todo["priority"] == priority_filter]

    if category_filter != "all":
        filtered = [todo for todo in filtered if todo["category"] == category_filter]

    return filtered


def build_stats(todo_items):
    total = len(todo_items)
    completed = sum(1 for todo in todo_items if todo["completed"])
    active = sum(1 for todo in todo_items if not todo["completed"])
    overdue = sum(1 for todo in todo_items if todo["is_overdue"])
    high_priority = sum(1 for todo in todo_items if not todo["completed"] and todo["priority"] == "high")

    return {
        "total": total,
        "completed": completed,
        "active": active,
        "overdue": overdue,
        "high_priority": high_priority,
        "completion_rate": int((completed / total) * 100) if total else 0,
    }


def parse_object_id(todo_id: str):
    try:
        return ObjectId(todo_id)
    except InvalidId:
        return None


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-key")
    app.config["MONGO_URI"] = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
    app.config["MONGO_DB_NAME"] = os.getenv("MONGO_DB_NAME", "todo_app")
    app.config["MONGO_MOCK_FALLBACK"] = os.getenv("MONGO_MOCK_FALLBACK", "true").lower() == "true"

    mongo_client = MongoClient(app.config["MONGO_URI"], serverSelectionTimeoutMS=3000)
    database = mongo_client[app.config["MONGO_DB_NAME"]]
    todos = database.todos
    fallback_message = None

    if app.config["MONGO_MOCK_FALLBACK"] and mongomock is not None:
        try:
            mongo_client.admin.command("ping")
        except PyMongoError:
            fallback_client = mongomock.MongoClient()
            database = fallback_client[app.config["MONGO_DB_NAME"]]
            todos = database.todos
            fallback_message = "MongoDB server not found, so the app is running with an in-memory demo database."

    def get_collection():
        try:
            mongo_client.admin.command("ping")
            return todos, None
        except ServerSelectionTimeoutError:
            if fallback_message:
                return todos, fallback_message
            return None, "MongoDB is not reachable. Start MongoDB and reload the page."
        except PyMongoError as exc:
            if fallback_message:
                return todos, fallback_message
            return None, f"MongoDB error: {exc}"

    @app.route("/", methods=["GET"])
    def index():
        collection, db_error = get_collection()
        todo_items = []
        stats = {"total": 0, "completed": 0, "active": 0, "overdue": 0, "high_priority": 0, "completion_rate": 0}
        categories = sorted(VALID_CATEGORIES)
        search_term = ""
        status_filter = "all"
        priority_filter = "all"
        category_filter = "all"

        if collection is not None:
            search_term, status_filter, priority_filter, category_filter = build_filters(request.args)
            todo_items = [normalize_todo(todo) for todo in collection.find()]
            stats = build_stats(todo_items)
            todo_items = apply_filters(todo_items, search_term, status_filter, priority_filter, category_filter)
            todo_items.sort(
                key=lambda item: (
                    item.get("completed", False),
                    PRIORITY_ORDER.get(item.get("priority", "medium"), 1),
                    ensure_utc(item.get("due_date")) is None,
                    ensure_utc(item.get("due_date")) or datetime.max.replace(tzinfo=UTC),
                    -(ensure_utc(item.get("created_at")) or datetime.min.replace(tzinfo=UTC)).timestamp(),
                )
            )

        return render_template(
            "index.html",
            todos=todo_items,
            db_error=db_error,
            stats=stats,
            search_term=search_term,
            status_filter=status_filter,
            priority_filter=priority_filter,
            category_filter=category_filter,
            categories=categories,
        )

    @app.route("/add", methods=["POST"])
    def add_todo():
        collection, db_error = get_collection()
        if collection is None:
            flash(db_error, "error")
            return redirect(url_for("index"))

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        priority = request.form.get("priority", "medium").lower()
        category = request.form.get("category", "Personal").strip() or "Personal"
        due_date = parse_due_date(request.form.get("due_date"))

        if not title:
            flash("Please enter a task title before adding it.", "error")
            return redirect(get_redirect_target())

        if priority not in VALID_PRIORITIES:
            priority = "medium"

        if category not in VALID_CATEGORIES:
            category = "Personal"

        if request.form.get("due_date") and due_date is None:
            flash("Please choose a valid due date.", "error")
            return redirect(get_redirect_target())

        collection.insert_one(
            {
                "title": title,
                "description": description,
                "category": category,
                "priority": priority,
                "due_date": due_date,
                "completed": False,
                "completed_at": None,
                "created_at": datetime.now(UTC),
            }
        )
        flash("Task added successfully.", "success")
        return redirect(get_redirect_target())

    @app.route("/update/<todo_id>", methods=["POST"])
    def update_todo(todo_id: str):
        collection, db_error = get_collection()
        if collection is None:
            flash(db_error, "error")
            return redirect(url_for("index"))

        object_id = parse_object_id(todo_id)
        if object_id is None:
            flash("Invalid task ID.", "error")
            return redirect(url_for("index"))

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        priority = request.form.get("priority", "medium").lower()
        category = request.form.get("category", "Personal").strip() or "Personal"
        due_date = parse_due_date(request.form.get("due_date"))

        if not title:
            flash("Task title cannot be empty.", "error")
            return redirect(get_redirect_target())

        if priority not in VALID_PRIORITIES:
            priority = "medium"

        if category not in VALID_CATEGORIES:
            category = "Personal"

        if request.form.get("due_date") and due_date is None:
            flash("Please choose a valid due date.", "error")
            return redirect(get_redirect_target())

        result = collection.update_one(
            {"_id": object_id},
            {
                "$set": {
                    "title": title,
                    "description": description,
                    "priority": priority,
                    "category": category,
                    "due_date": due_date,
                    "updated_at": datetime.now(UTC),
                }
            },
        )
        if result.matched_count == 0:
            flash("Task not found.", "error")
            return redirect(get_redirect_target())

        flash("Task updated.", "success")
        return redirect(get_redirect_target())

    @app.route("/toggle/<todo_id>", methods=["POST"])
    def toggle_todo(todo_id: str):
        collection, db_error = get_collection()
        if collection is None:
            flash(db_error, "error")
            return redirect(url_for("index"))

        object_id = parse_object_id(todo_id)
        if object_id is None:
            flash("Invalid task ID.", "error")
            return redirect(get_redirect_target())

        todo = collection.find_one({"_id": object_id})
        if todo is None:
            flash("Task not found.", "error")
            return redirect(get_redirect_target())

        new_state = not todo.get("completed", False)
        collection.update_one(
            {"_id": object_id},
            {"$set": {"completed": new_state, "completed_at": datetime.now(UTC) if new_state else None}},
        )
        flash("Task updated.", "success")
        return redirect(get_redirect_target())

    @app.route("/delete/<todo_id>", methods=["POST"])
    def delete_todo(todo_id: str):
        collection, db_error = get_collection()
        if collection is None:
            flash(db_error, "error")
            return redirect(url_for("index"))

        object_id = parse_object_id(todo_id)
        if object_id is None:
            flash("Invalid task ID.", "error")
            return redirect(get_redirect_target())

        collection.delete_one({"_id": object_id})
        flash("Task deleted.", "success")
        return redirect(get_redirect_target())

    @app.route("/clear-completed", methods=["POST"])
    def clear_completed():
        collection, db_error = get_collection()
        if collection is None:
            flash(db_error, "error")
            return redirect(url_for("index"))

        deleted_count = collection.delete_many({"completed": True}).deleted_count
        flash(f"Cleared {deleted_count} completed task(s).", "success")
        return redirect(get_redirect_target())

    return app


app = create_app()


if __name__ == "__main__":
    debug_mode = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=5000, debug=debug_mode)
