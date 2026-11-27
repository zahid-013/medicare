"""Small, explicit examples of the project's design patterns."""
from abc import ABC, abstractmethod


# Factory Method: centralizes construction of role-specific user objects.
class User(ABC):
    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def dashboard(self) -> str:
        raise NotImplementedError


class Patient(User):
    def dashboard(self) -> str:
        return "patient"


class Doctor(User):
    def dashboard(self) -> str:
        return "doctor"


class Admin(User):
    def dashboard(self) -> str:
        return "admin"


class UserFactory:
    @staticmethod
    def create(role: str, name: str) -> User:
        types = {"patient": Patient, "doctor": Doctor, "admin": Admin}
        try:
            return types[role.lower()](name)
        except KeyError as exc:
            raise ValueError("Unsupported user role") from exc


# Structural pattern: Repository hides SQL details from business logic.
class AppointmentRepository:
    def __init__(self, connection):
        self.connection = connection

    def create(self, patient_id: int, doctor_id: int, date: str, time: str) -> int:
        cursor = self.connection.execute(
            "INSERT INTO appointments(patient_id, doctor_id, date, time, status) VALUES (?, ?, ?, ?, 'Booked')",
            (patient_id, doctor_id, date, time),
        )
        self.connection.commit()
        return cursor.lastrowid

    def all(self):
        return self.connection.execute(
            "SELECT a.*, p.name AS patient_name, d.name AS doctor_name "
            "FROM appointments a JOIN users p ON p.id=a.patient_id "
            "JOIN users d ON d.id=a.doctor_id ORDER BY a.date, a.time"
        ).fetchall()

    def cancel(self, appointment_id: int) -> bool:
        cursor = self.connection.execute(
            "UPDATE appointments SET status='Cancelled' WHERE id=? AND status='Booked'",
            (appointment_id,),
        )
        self.connection.commit()
        return cursor.rowcount == 1


# Behavioral pattern: Observer notifies subscribers after booking.
class AppointmentObserver(ABC):
    @abstractmethod
    def update(self, appointment: dict) -> None:
        raise NotImplementedError


class ConsoleNotifier(AppointmentObserver):
    def update(self, appointment: dict) -> None:
        print(f"Appointment booked: {appointment['date']} at {appointment['time']}")


class AppointmentSubject:
    def __init__(self):
        self._observers = []

    def subscribe(self, observer: AppointmentObserver) -> None:
        self._observers.append(observer)

    def notify(self, appointment: dict) -> None:
        for observer in self._observers:
            observer.update(appointment)
