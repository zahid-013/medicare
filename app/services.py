from datetime import date
from app.patterns import AppointmentSubject, ConsoleNotifier

class AppointmentService:
    def __init__(self, repository, subject=None):
        self.repository = repository
        self.subject = subject or AppointmentSubject()
        self.subject.subscribe(ConsoleNotifier())

    def book(self, patient_id, doctor_id, appointment_date, appointment_time):
        if not patient_id or not doctor_id:
            raise ValueError("Patient and doctor are required")
        try:
            parsed = date.fromisoformat(appointment_date)
        except (TypeError, ValueError) as exc:
            raise ValueError("Date must use YYYY-MM-DD format") from exc
        if parsed < date.today():
            raise ValueError("Appointment date cannot be in the past")
        if not appointment_time:
            raise ValueError("Appointment time is required")
        appointment_id = self.repository.create(patient_id, doctor_id, appointment_date, appointment_time)
        self.subject.notify({"id": appointment_id, "date": appointment_date, "time": appointment_time})
        return appointment_id
