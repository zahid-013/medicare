# MediCare – Software Engineering Project Report

**Course:** CSE 3206 – Software Engineering Sessional (22 Series)  
**Department:** Computer Science & Engineering, Rajshahi University of Engineering & Technology  
**Project:** Clinic Appointment & Patient Management System  
**Student:** [Your name]  **Roll:** [Your roll]  **Section/Series:** 22 Series

## 1. Introduction
MediCare is a web-based clinic management prototype. It provides patient and doctor accounts, appointment booking and cancellation, and prescription entry. The purpose is to reduce manual appointment coordination and demonstrate a maintainable software development process.

## 2. Requirements
### 2.1 Functional requirements
- FR1: A patient or doctor can register and log in.
- FR2: The system stores password hashes rather than plain-text passwords.
- FR3: Patients can view registered doctors and book appointments.
- FR4: Patients can view appointments and cancel a booked appointment.
- FR5: Doctors can view the appointment list and save prescription notes against an appointment.
- FR6: The application persists users, appointments and prescriptions in SQLite.
- FR7: The application restricts booking to patient accounts and prescription entry to doctor accounts.

### 2.2 Non-functional requirements
- NFR1 Usability: forms have clear labels and validation messages.
- NFR2 Maintainability: routes, persistence, services and patterns are separated into modules.
- NFR3 Reliability: invalid appointment input is rejected before database insertion.
- NFR4 Security: passwords are hashed; production deployment must add CSRF protection, secure cookies, HTTPS and stronger authorization.
- NFR5 Extensibility: notification observers and repositories can be extended without rewriting route handlers.
- NFR6 Portability: Python and SQLite allow local execution without a separate database server.

### 2.3 User stories
- As a patient, I want to create an account so that I can use clinic services.
- As a patient, I want to book an appointment with a doctor so that I can request a consultation.
- As a patient, I want to cancel a booked appointment so that an outdated booking is not retained.
- As a doctor, I want to see appointments so that I can prepare for consultations.
- As a doctor, I want to save prescription notes so that treatment information is recorded.

### 2.4 Use-case summary
Actors: Patient, Doctor. Patient use cases: Register, Login, View Doctors, Book Appointment, View Appointments, Cancel Appointment. Doctor use cases: Register, Login, View Appointments, Add Prescription.

## 3. Prototype / interface mock-up
The implementation includes a landing page, registration page, login page and role-aware dashboard. A low-fidelity prototype can be represented as:

```text
+------------------------------------------------------+
| MediCare                    Login | Register          |
+------------------------------------------------------+
| Clinic care, organized.                              |
| Book appointments and coordinate clinic operations. |
| [Get started]                                        |
+------------------------------------------------------+

Patient dashboard:
+----------------------+-------------------------------+
| Book appointment     | Appointment list              |
| Doctor [dropdown]    | Patient | Doctor | Date | ...  |
| Date   [date]        | ...                           |
| Time   [time]        | [Cancel]                      |
| [Book]               |                               |
+----------------------+-------------------------------+
```

## 4. Process model: Incremental
The Incremental model was selected because the system can be delivered in small, testable releases. Increment 1 covers registration and login; Increment 2 adds doctor records and appointment booking; Increment 3 adds cancellation and prescriptions; Increment 4 adds automated testing and CI. Feedback after each increment can guide the next release. This is more flexible than delivering every feature at the end of a strict Waterfall sequence.

## 5. System design and design patterns
### 5.1 Architecture
The application uses a simple layered structure: browser templates → Flask routes/controllers → service layer → repository → SQLite. The service layer validates appointment rules; the repository owns SQL; the observer handles post-booking notification events.

### 5.2 Patterns
**Factory Method (creational):** `UserFactory` creates Patient, Doctor or Admin objects from a role. It centralizes object creation. Alternative rejected: repeating role-specific constructors and conditionals across the application.

**Repository (structural):** `AppointmentRepository` provides create, list and cancel operations while hiding SQL from route handlers. Alternative rejected: writing SQL directly in every route, which couples persistence and web concerns and complicates testing.

**Observer (behavioral):** `AppointmentSubject` notifies registered observers after a successful booking. A console notifier is supplied; future email/SMS observers can subscribe. Alternative rejected: hard-coding notification delivery into the booking route/service, which makes new channels harder to add.

### 5.3 UML class diagram
```mermaid
classDiagram
 class User {<<abstract>> +name: str +dashboard() str}
 class Patient
 class Doctor
 class Admin
 class UserFactory {+create(role,name) User}
 User <|-- Patient
 User <|-- Doctor
 User <|-- Admin
 UserFactory ..> User : creates
 class AppointmentRepository {+create() int +all() rows +cancel() bool}
 class AppointmentService {+book() int}
 class AppointmentSubject {+subscribe(observer) +notify(appointment)}
 class AppointmentObserver {<<interface>> +update(appointment)}
 class ConsoleNotifier {+update(appointment)}
 AppointmentService --> AppointmentRepository
 AppointmentService --> AppointmentSubject
 AppointmentSubject o--> AppointmentObserver
 AppointmentObserver <|.. ConsoleNotifier
```

## 6. Testing strategy
TDD follows Red → Green → Refactor: write a failing test for appointment validation, implement the smallest change to pass, then refactor while keeping tests green. The repository is mocked in service tests so validation and notification behavior can be tested without a real database. The observer is also mocked to verify notification. Flask test-client tests cover the home page, registration/login and authentication redirect. Selenium provides a headless browser test for the rendered homepage.

==================================== test session starts ====================================
platform win32 -- Python 3.11.9, pytest-8.3.4, pluggy-1.7.0 -- D:\cse 3206\medicare\venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: D:\cse 3206\medicare
configfile: pytest.ini
testpaths: tests
plugins: cov-6.0.0
collected 10 items                                                                           

tests/test_selenium.py::test_homepage_title_with_selenium SKIPPED (Set RUN_SELENIU...) [ 10%]
tests/test_services.py::test_booking_creates_record_and_notifies_observer PASSED       [ 20%]
tests/test_services.py::test_invalid_booking_is_rejected[None-2-2026-11-28-10:00] PASSED [ 30%]
tests/test_services.py::test_invalid_booking_is_rejected[1-2-not-a-date-10:00] PASSED  [ 40%]
tests/test_services.py::test_invalid_booking_is_rejected[1-2-2026-11-26-10:00] PASSED  [ 50%]
tests/test_services.py::test_invalid_booking_is_rejected[1-2-2026-11-28-] PASSED       [ 60%]
tests/test_services.py::test_user_factory_creates_role_specific_user PASSED            [ 70%]
tests/test_web.py::test_home_page PASSED                                               [ 80%]
tests/test_web.py::test_register_and_login PASSED                                      [ 90%]
tests/test_web.py::test_dashboard_requires_login PASSED                                [100%]

---------- coverage: platform win32, python 3.11.9-final-0 -----------
Name              Stmts   Miss  Cover   Missing
-----------------------------------------------
app\__init__.py       0      0   100%
app\db.py            14      0   100%
app\main.py         104     37    64%   39-40, 45-47, 50, 60, 65-66, 79-89, 94-98, 103-115, 120
app\patterns.py      52     10    81%   12, 17, 27, 46-51, 61-66, 73
app\services.py      21      0   100%
-----------------------------------------------
TOTAL               191     47    75%


=============================== 9 passed, 1 skipped in 0.90s ================================
(venv) PS D:\cse 3206\medicare> 

## 7. Configuration management
Branch naming convention: `feature/<short-description>`, `bugfix/<short-description>`, `test/<short-description>`, and `ci/<short-description>`. Use small commits such as `feat: add patient registration`, `test: cover appointment validation`, and `ci: run pytest on pull requests`. Open pull requests into `main`, request a peer review, and merge only after checks pass.

**Evidence to add from your actual GitHub repository:** repository URL; accepted PR URL/screenshot; revised or rejected PR URL/screenshot; merge-conflict screenshot and a short explanation of the conflicting files/lines and resolution; commit history screenshot. Suggested conflict exercise: change the same README paragraph on two branches, merge the first, then resolve the second branch's conflict by keeping the correct combined instructions.

## 8. Self-directed learning: GitHub Actions
GitHub Actions was selected as the additional tool because automated feedback is useful for a project that changes through feature branches and pull requests. The workflow in `.github/workflows/ci.yml` checks out the repository, configures Python, installs dependencies and runs pytest on pushes and pull requests to `main`. Compared with Jenkins, GitHub Actions requires less infrastructure for a small GitHub-hosted student project and integrates directly with pull requests. Jenkins is powerful and self-hostable, but it requires a separately managed server/agent setup. The workflow should be verified by pushing the project to GitHub and observing a successful run; attach a screenshot of the actual run.

## 9. Limitations and future improvements
The prototype does not yet prevent overlapping doctor bookings, provide full per-record authorization, send real reminders, or implement production-grade audit/security controls. Future work includes doctor availability calendars, email/SMS reminders, database migrations, role/ownership authorization, CSRF protection, deployment with environment secrets, and additional Selenium workflows.

## 10. Conclusion
MediCare demonstrates an incremental SDLC, layered design, three design patterns, persistent storage, unit and UI testing scaffolding, mocks, Git workflow and a CI pipeline. The next step is to validate the application with real peer reviews and CI evidence, then improve security and scheduling rules.
