import os
from functools import wraps

from flask import Flask, flash, g, jsonify, redirect, render_template, request, session, url_for

from lead_service import (
    authenticate_user,
    assign_lead,
    append_note,
    close_db,
    create_lead,
    get_db,
    init_db,
    update_lead_status,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("DATABASE", os.path.join(BASE_DIR, "lead_management.db"))


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY="dev-secret-key",
        DATABASE=DB_PATH,
    )
    if test_config is not None:
        app.config.update(test_config)

    app.teardown_appcontext(close_db)

    @app.before_request
    def load_user():
        g.user = None
        if "user_id" in session:
            g.user = get_db().execute("SELECT * FROM users WHERE id = ?", (session["user_id"],)).fetchone()

    def login_required(role=None):
        def decorator(f):
            @wraps(f)
            def wrapped(*args, **kwargs):
                if not g.user:
                    flash("Please log in first", "danger")
                    return redirect(url_for("login_page"))
                if role and g.user["role"] != role:
                    flash("You do not have permission", "danger")
                    return redirect(url_for("dashboard"))
                return f(*args, **kwargs)

            return wrapped

        return decorator

    @app.route("/")
    def home():
        return render_template("home.html")

    @app.route("/login", methods=["GET", "POST"])
    def login_page():
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "").strip()
            user = authenticate_user(username, password)
            if user:
                session["user_id"] = user["id"]
                flash(f"Logged in as {user['username']} ({user['role']})", "success")
                return redirect(url_for("dashboard"))
            flash("Invalid credentials", "danger")
        return render_template("login.html")

    @app.route("/logout")
    def logout():
        session.clear()
        flash("You have been logged out", "info")
        return redirect(url_for("home"))

    @app.route("/dashboard")
    @login_required()
    def dashboard():
        leads = get_db().execute("SELECT * FROM leads ORDER BY id DESC").fetchall()
        users = get_db().execute("SELECT * FROM users ORDER BY id").fetchall()
        return render_template("dashboard.html", leads=leads, users=users)

    @app.route("/leads", methods=["POST"])
    def submit_lead():
        try:
            create_lead(request.form)
        except ValueError as exc:
            flash(str(exc), "danger")
            return redirect(url_for("home"))
        flash("Thanks! Your lead was captured.", "success")
        return redirect(url_for("home"))

    @app.route("/leads/<int:lead_id>", methods=["GET"])
    @login_required()
    def lead_detail(lead_id):
        lead = get_db().execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone()
        activities = get_db().execute("SELECT * FROM activities WHERE lead_id = ? ORDER BY id DESC", (lead_id,)).fetchall()
        users = get_db().execute("SELECT * FROM users ORDER BY id").fetchall()
        if not lead:
            flash("Lead not found", "danger")
            return redirect(url_for("dashboard"))
        return render_template("lead_detail.html", lead=lead, activities=activities, users=users)

    @app.route("/leads/<int:lead_id>/status", methods=["POST"])
    @login_required()
    def update_status(lead_id):
        status = request.form.get("status", "New")
        update_lead_status(lead_id, status)
        flash("Status updated", "success")
        return redirect(url_for("lead_detail", lead_id=lead_id))

    @app.route("/leads/<int:lead_id>/assign", methods=["POST"])
    @login_required(role="admin")
    def assign_lead_route(lead_id):
        assigned_to = request.form.get("assigned_to")
        assign_lead(lead_id, assigned_to)
        flash("Lead assigned", "success")
        return redirect(url_for("lead_detail", lead_id=lead_id))

    @app.route("/leads/<int:lead_id>/note", methods=["POST"])
    @login_required()
    def add_note(lead_id):
        note = request.form.get("note", "").strip()
        if note:
            append_note(lead_id, note)
            flash("Note saved", "success")
        return redirect(url_for("lead_detail", lead_id=lead_id))

    @app.route("/api/leads")
    @login_required()
    def api_leads():
        if not g.user:
            return jsonify({"error": "Authentication required"}), 401

        try:
            page = int(request.args.get("page", 1))
            per_page = int(request.args.get("per_page", 10))
        except ValueError:
            return jsonify({"error": "page and per_page must be integers"}), 400

        if page < 1 or per_page < 1:
            return jsonify({"error": "page and per_page must be positive"}), 400

        status = request.args.get("status")
        query = "SELECT * FROM leads"
        params = []
        if status:
            query += " WHERE status = ?"
            params.append(status)
        query += " ORDER BY id DESC LIMIT ? OFFSET ?"
        params.extend([per_page, (page - 1) * per_page])
        rows = get_db().execute(query, params).fetchall()
        leads = [dict(row) for row in rows]
        return jsonify({"items": leads, "page": page, "per_page": per_page, "role": g.user["role"]}), 200

    @app.route("/debug/info")
    def debug_info():
        db_path = app.config.get("DATABASE")
        rows = get_db().execute("SELECT id, username, role FROM users ORDER BY id").fetchall()
        users = [dict(row) for row in rows]
        return jsonify({
            "working_dir": os.getcwd(),
            "db_path": db_path,
            "users": users,
        })

    return app


app = create_app()


if __name__ == "__main__":
    with app.app_context():
        init_db()
    app.run(debug=True)
