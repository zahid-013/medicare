# MediCare – Clinic Appointment & Patient Management System

A Flask + SQLite teaching project for CSE 3206 Software Engineering Sessional. It demonstrates modular development, three design patterns, automated tests, mocking, browser-test scaffolding, and CI with GitHub Actions.

## Features
- Patient and doctor registration/login with password hashing
- Role-aware dashboard
- Doctor directory and appointment booking
- Appointment listing and cancellation
- Doctor prescription entry
- SQLite persistent storage

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m app.main
```
Open http://127.0.0.1:5000. Register one doctor and one patient in separate sessions to test booking. Set `SECRET_KEY` and `DATABASE` environment variables outside local development.

## Tests
```bash
pytest
```
Coverage is reported by pytest-cov. Browser test is optional: start the app, install Chrome/Chromedriver compatible with Selenium, then run `RUN_SELENIUM=1 pytest tests/test_selenium.py`.

## Design patterns
1. **Factory Method** – `UserFactory` constructs role-specific users. Rejected alternative: direct role conditionals spread throughout routes, which duplicate construction logic.
2. **Repository** – `AppointmentRepository` encapsulates SQL. Rejected alternative: embedding SQL in Flask route handlers, which couples persistence to HTTP logic.
3. **Observer** – `AppointmentSubject` notifies subscribers after booking. Rejected alternative: hard-coding notification calls in the booking service, which makes adding SMS/email channels harder.

## Git workflow to perform and document
Use branches such as `feature/authentication`, `feature/appointment-booking`, `feature/prescriptions`, `test/selenium`, and `ci/github-actions`. Open PRs into `main`; request a peer review. Record one PR accepted and one PR revised/rejected only after those events actually happen. For a merge-conflict demonstration, edit the same README line on two branches, commit both, merge one, then merge the other and resolve the conflict manually. Include real screenshots/links in the report; do not fabricate evidence.

## Scope and limitations
This is an academic prototype, not production medical software. It does not yet include email/SMS delivery, doctor availability-slot conflict detection, audit logging, CSRF protection, deployment hardening, or regulatory compliance. Do not store real patient information. Extend with migrations, authorization checks per appointment, secure secret management, and a real notification provider before any real-world use.
