from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import date
from Database import database, repository
from Integration.smartpark_service import SmartParkService, stamp


def blocked(action):
    try:
        action()
    except ValueError:
        return
    raise AssertionError("Expected operation to be blocked")


def test_driver():
    s = SmartParkService()
    day = date(2028, 1, 15)
    now = stamp(day, 14)
    s.now = lambda: now
    s.register("One", "one@example.com", "SmartTest123")
    s.register("Two", "two@example.com", "SmartTest123")
    s.login("one@example.com", "SmartTest123")
    repository.add_parking_space("A1", "Standard")
    s.load_data()
    s.register_vehicle("CAR 5", "Car")
    assert not s.parking_schedule()
    rid = s.reserve_space("A1", "CAR 5", "Hourly", day, None, 17, 18)
    slot = s.parking_schedule()["A1"][0]
    assert slot == ("Reserved", "From 15/01/28  05:00 PM\nTo 15/01/28  06:00 PM", True)
    blocked(lambda: s.remove_vehicle("CAR 5"))
    now = stamp(day, 17)
    assert not s.parking_schedule()["A1"][0][2]
    s.check_in(rid)
    assert s.parking_schedule()["A1"][0][0] == "Occupied"
    blocked(lambda: s.remove_vehicle("CAR 5"))
    now += 3601
    assert "Overdue" in s.parking_schedule()["A1"][0][1]
    s.check_out(rid)
    assert not s.parking_schedule()
    s.login("two@example.com", "SmartTest123")
    blocked(lambda: s.remove_vehicle("CAR 5"))
    s.login("one@example.com", "SmartTest123")
    s.remove_vehicle("CAR 5")
    s.load_data()
    assert not s.get_my_vehicles()
    assert s.get_my_reservations()[0]["total_fee"] == 40
    s.register_vehicle("CAR 5", "Car")
    assert len(s.get_my_vehicles()) == 1
    print("Driver tests passed")


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        database.DB_PATH = Path(folder) / "test.db"
        test_driver()
