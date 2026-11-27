from datetime import date, timedelta
from unittest.mock import Mock
import pytest
from app.services import AppointmentService
from app.patterns import UserFactory, AppointmentSubject


def test_booking_creates_record_and_notifies_observer(): 
    repo = Mock()
    repo.create.return_value = 17
    observer = Mock()
    subject = AppointmentSubject()
    subject.subscribe(observer)
    service = AppointmentService(repo, subject)
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    result = service.book(1, 2, tomorrow, "10:30")
    assert result == 17
    repo.create.assert_called_once_with(1, 2, tomorrow, "10:30")
    observer.update.assert_called_once_with({"id": 17, "date": tomorrow, "time": "10:30"})

@pytest.mark.parametrize("patient,doctor,date_value,time_value", [
    (None, 2, (date.today()+timedelta(days=1)).isoformat(), "10:00"),
    (1, 2, "not-a-date", "10:00"),
    (1, 2, (date.today()-timedelta(days=1)).isoformat(), "10:00"),
    (1, 2, (date.today()+timedelta(days=1)).isoformat(), ""),
])
def test_invalid_booking_is_rejected(patient, doctor, date_value, time_value):
    repo = Mock()
    with pytest.raises(ValueError):
        AppointmentService(repo).book(patient, doctor, date_value, time_value)
    repo.create.assert_not_called()

def test_user_factory_creates_role_specific_user():
    assert UserFactory.create("doctor", "Dr. A").dashboard() == "doctor"
    with pytest.raises(ValueError):
        UserFactory.create("unknown", "X")
