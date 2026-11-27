import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from app.db import initialize, connect
from app.patterns import AppointmentRepository
from app.services import AppointmentService


def create_app(test_config=None):
    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    app.config.update(SECRET_KEY=os.environ.get("SECRET_KEY", "dev-secret-change-me"), DATABASE=os.environ.get("DATABASE", "medicare.db"))
    if test_config:
        app.config.update(test_config)
    initialize(app.config["DATABASE"])

    def db():
        return connect(app.config["DATABASE"])

    def login_required(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if "user_id" not in session:
                flash("Please log in first.")
                return redirect(url_for("login"))
            return fn(*args, **kwargs)
        return wrapper

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            name, email = request.form.get("name", "").strip(), request.form.get("email", "").strip().lower()
            password, role = request.form.get("password", ""), request.form.get("role", "patient")
            if not name or not email or len(password) < 6 or role not in ("patient", "doctor"):
                flash("Enter valid details. Password must contain at least 6 characters.")
                return render_template("register.html"), 400
            try:
                conn = db()
                conn.execute("INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)", (name,email,generate_password_hash(password),role))
                conn.commit()
            except Exception:
                flash("That email may already be registered.")
                return render_template("register.html"), 409
            flash("Registration successful. Please log in.")
            return redirect(url_for("login"))
        return render_template("register.html")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            conn = db()
            user = conn.execute("SELECT * FROM users WHERE email=?", (request.form.get("email", "").lower(),)).fetchone()
            if user and check_password_hash(user["password"], request.form.get("password", "")):
                session.update(user_id=user["id"], name=user["name"], role=user["role"])
                return redirect(url_for("dashboard"))
            flash("Invalid email or password.")
        return render_template("login.html")

    @app.get("/logout")
    def logout():
        session.clear()
        return redirect(url_for("index"))

    @app.get("/dashboard")
    @login_required
    def dashboard():
        conn = db()
        doctors = conn.execute("SELECT id,name,specialization FROM users WHERE role='doctor'").fetchall()
        appointments = AppointmentRepository(conn).all()
        return render_template("dashboard.html", doctors=doctors, appointments=appointments)

    @app.post("/appointments")
    @login_required
    def book_appointment():
        if session.get("role") != "patient":
            flash("Only patients can book appointments.")
            return redirect(url_for("dashboard"))
        doctor_id = request.form.get("doctor_id", type=int)
        try:
            service = AppointmentService(AppointmentRepository(db()))
            service.book(session["user_id"], doctor_id, request.form.get("date", ""), request.form.get("time", ""))
            flash("Appointment booked successfully.")
        except (ValueError, TypeError) as exc:
            flash(str(exc))
        return redirect(url_for("dashboard"))

    @app.post("/appointments/<int:appointment_id>/cancel")
    @login_required
    def cancel_appointment(appointment_id):
        if AppointmentRepository(db()).cancel(appointment_id):
            flash("Appointment cancelled.")
        else:
            flash("Appointment could not be cancelled.")
        return redirect(url_for("dashboard"))

    @app.post("/prescriptions")
    @login_required
    def prescription():
        if session.get("role") != "doctor":
            flash("Only doctors can create prescriptions.")
            return redirect(url_for("dashboard"))
        appointment_id = request.form.get("appointment_id", type=int)
        notes = request.form.get("notes", "").strip()
        if not appointment_id or not notes:
            flash("Appointment and prescription notes are required.")
        else:
            conn = db()
            conn.execute("INSERT INTO prescriptions(appointment_id,notes) VALUES(?,?)", (appointment_id, notes))
            conn.commit()
            flash("Prescription saved.")
        return redirect(url_for("dashboard"))

    return app

if __name__ == "__main__":
    create_app().run(debug=True)
