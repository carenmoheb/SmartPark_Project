import sqlite3
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

from Database import authentication as auth
from Database import database, repository as db
from Integration.smartpark_service import SmartParkService, stamp


def create_legacy_schema_db(db_path: Path, future_start: int, future_end: int):
    con = sqlite3.connect(db_path)
    try:
        con.executescript("""
            CREATE TABLE Users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('Driver', 'Admin'))
            );
            CREATE TABLE Vehicles (
                plate_number TEXT PRIMARY KEY NOT NULL,
                user_id INTEGER NOT NULL,
                vehicle_type TEXT NOT NULL CHECK(vehicle_type IN ('Car', 'Motorcycle', 'Electric Vehicle')),
                FOREIGN KEY (user_id) REFERENCES Users(user_id)
            );
            CREATE TABLE ParkingSpaces (
                space_id TEXT PRIMARY KEY NOT NULL,
                space_type TEXT NOT NULL CHECK(space_type IN ('Standard', 'Motorcycle', 'EV Charging')),
                status TEXT NOT NULL DEFAULT 'Available' CHECK(status IN ('Available', 'Reserved', 'Occupied')),
                is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0, 1))
            );
            CREATE TABLE Reservations (
                reservation_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                plate_number TEXT NOT NULL,
                space_id TEXT NOT NULL,
                pricing_type TEXT NOT NULL CHECK(pricing_type IN ('Hourly', 'Daily', 'Weekend')),
                duration REAL NOT NULL CHECK(duration > 0),
                total_fee REAL NOT NULL CHECK(total_fee >= 0),
                status TEXT NOT NULL DEFAULT 'Reserved' CHECK(status IN ('Reserved', 'Active', 'Completed', 'Cancelled')),
                FOREIGN KEY (user_id) REFERENCES Users(user_id),
                FOREIGN KEY (plate_number) REFERENCES Vehicles(plate_number),
                FOREIGN KEY (space_id) REFERENCES ParkingSpaces(space_id)
            );
        """)
        con.execute(
            "INSERT INTO Users (user_id, name, email, password_hash, role) VALUES (1, 'Admin', 'admin@test.com', ?, 'Admin')",
            (auth.hash_password("Admin123"),),
        )
        con.execute(
            "INSERT INTO Users (user_id, name, email, password_hash, role) VALUES (2, 'Driver', 'driver@test.com', ?, 'Driver')",
            (auth.hash_password("Driver123"),),
        )
        con.execute("INSERT INTO Vehicles VALUES ('A123', 2, 'Car')")
        con.execute("INSERT INTO Vehicles VALUES ('DAS345', 2, 'Electric Vehicle')")
        con.execute("INSERT INTO Vehicles VALUES ('YNN789', 2, 'Car')")
        con.execute("INSERT INTO ParkingSpaces VALUES ('A123', 'Standard', 'Occupied', 1)")
        con.execute("INSERT INTO ParkingSpaces VALUES ('E9', 'EV Charging', 'Reserved', 1)")
        con.execute("INSERT INTO ParkingSpaces VALUES ('A5', 'Standard', 'Available', 1)")
        con.execute(
            "INSERT INTO Reservations VALUES (1, 2, 'A123', 'A123', 'Hourly', 2.0, 40.0, 'Active')"
        )
        con.execute(
            "INSERT INTO Reservations VALUES (2, 2, 'DAS345', 'E9', 'Weekend', 5.0, 75.0, 'Reserved')"
        )
        con.commit()
    finally:
        con.close()


def test_legacy_migration_and_preserves_scheduled():
    day = date(2027, 11, 25)
    t_now = stamp(day, 15)
    t_start = stamp(day, 17)
    t_end = stamp(day, 19)

    with TemporaryDirectory() as folder:
        database.DB_PATH = Path(folder) / "legacy.db"
        create_legacy_schema_db(database.DB_PATH, t_start, t_end)

        # First migrate schema and clean up legacy undated bookings
        database.initialize_database()
        backups = list(Path(folder).glob("smartpark-before-schedule-*.db"))
        assert len(backups) == 1

        # Add a valid scheduled reservation on A5 (5 PM to 7 PM) and verify a second cleanup scenario
        with closing(database.get_connection()) as con, con:
            con.execute("""
                INSERT INTO Reservations
                    (reservation_id, user_id, plate_number, space_id, pricing_type,
                     starts, arrival_limit, due, duration, total_fee, status)
                VALUES (3, 2, 'YNN789', 'A5', 'Hourly', ?, ?, ?, 2.0, 40.0, 'Reserved')
            """, (t_start, t_end, t_end))
            # Re-introduce legacy undated records in an already-migrated schema to test cleanup backup too
            con.execute("UPDATE Reservations SET status='Active' WHERE reservation_id=1")
            con.execute("UPDATE Reservations SET status='Reserved' WHERE reservation_id=2")
            con.execute("UPDATE ParkingSpaces SET status='Occupied' WHERE space_id='A123'")
            con.execute("UPDATE ParkingSpaces SET status='Reserved' WHERE space_id='E9'")

        class FixedService(SmartParkService):
            def now(self):
                return t_now

        service = FixedService()
        cleanup_backups = list(Path(folder).glob("smartpark-before-legacy-cleanup-*.db"))
        assert len(cleanup_backups) == 1

        r1 = db.get_reservation(1)
        r2 = db.get_reservation(2)
        r3 = db.get_reservation(3)
        assert r1["status"] == "Completed" and r1["total_fee"] == 40.0
        assert r2["status"] == "Cancelled" and r2["pricing_type"] == "Weekend" and r2["total_fee"] == 75.0
        assert r3["status"] == "Reserved" and r3["starts"] == t_start and r3["due"] == t_end

        service.login("admin@test.com", "Admin123")
        spaces = {s["space_id"]: s["status"] for s in service.get_all_spaces()}
        assert spaces == {"A123": "Available", "E9": "Available", "A5": "Available"}

        db_spaces = {s["space_id"]: s["status"] for s in db.get_all_parking_spaces()}
        assert db_spaces == spaces

        dash = service.get_dashboard()
        assert dash == {"total": 3, "available": 3, "reserved": 0, "occupied": 0}
        for sid, st in spaces.items():
            assert service.parking_service.get_dashboard_status(sid) == st

        # A123 and E9 can be reserved again by their vehicles
        service.login("driver@test.com", "Driver123")
        assert "A123" in service.quote("A123", "Hourly", day, None, 17, 18)[0]
        assert "E9" in service.quote("DAS345", "Hourly", day, None, 17, 18)[0]
        sched = service.parking_schedule()
        assert "A123" not in sched and "E9" not in sched
        assert sched["A5"][0][2] is True
        # Ensure privacy: no personal details in schedule
        assert "YNN789" not in sched["A5"][0][1]
        assert "Driver" not in sched["A5"][0][1]


def test_expiration_sync_and_overdue_occupancy():
    day = date(2027, 11, 25)
    current_time = [stamp(day, 15)]

    with TemporaryDirectory() as folder:
        database.DB_PATH = Path(folder) / "sync.db"

        class MockService(SmartParkService):
            def now(self):
                return current_time[0]

        s = MockService()
        s.register("Admin", "admin@test.com", "Admin123")
        with closing(database.get_connection()) as con, con:
            con.execute("UPDATE Users SET role='Admin' WHERE email='admin@test.com'")
        s.register("Driver", "driver@test.com", "Driver123")
        db.add_parking_space("A1", "Standard")
        db.add_parking_space("A2", "Standard")
        s.load_data()

        s.login("driver@test.com", "Driver123")
        s.register_vehicle("CAR 1", "Car")
        s.register_vehicle("CAR 2", "Car")

        # Book A1 from 5 PM to 6 PM, A2 from 5 PM to 6 PM
        rid_active = s.reserve_space("A1", "CAR 1", "Hourly", day, None, 17, 18)
        rid_missed = s.reserve_space("A2", "CAR 2", "Hourly", day, None, 17, 18)

        # Before 5 PM: both spaces are Available in DB, C++, Observer, and Dashboard
        s.login("admin@test.com", "Admin123")
        assert s.get_dashboard() == {"total": 2, "available": 2, "reserved": 0, "occupied": 0}
        assert {x["space_id"]: x["status"] for x in db.get_all_parking_spaces()} == {"A1": "Available", "A2": "Available"}

        # At 5:00 PM: both enter Reserved window and SQLite syncs even without missed bookings
        current_time[0] = stamp(day, 17)
        assert s.get_dashboard() == {"total": 2, "available": 0, "reserved": 2, "occupied": 0}
        assert {x["space_id"]: x["status"] for x in db.get_all_parking_spaces()} == {"A1": "Reserved", "A2": "Reserved"}

        # Driver checks into A1, never checks into A2
        s.login("driver@test.com", "Driver123")
        s.check_in(rid_active)

        # At 6:05 PM: A2 expires automatically -> Cancelled & Available; A1 remains Occupied & Overdue!
        current_time[0] = stamp(day, 18) + 300
        s.login("admin@test.com", "Admin123")
        dash = s.get_dashboard()
        assert dash == {"total": 2, "available": 1, "reserved": 0, "occupied": 1}
        assert db.get_reservation(rid_missed)["status"] == "Cancelled"
        assert db.get_reservation(rid_active)["status"] == "Active"
        assert {x["space_id"]: x["status"] for x in db.get_all_parking_spaces()} == {"A1": "Occupied", "A2": "Available"}
        assert s.parking_service.get_dashboard_status("A1") == "Occupied"
        assert s.parking_service.get_dashboard_status("A2") == "Available"

        # Reloading from DB keeps A1 Occupied (overdue) and A2 Available
        s.load_data()
        s.login("driver@test.com", "Driver123")
        assert "Overdue" in s.parking_schedule()["A1"][0][1]
        preview = s.checkout_preview(rid_active)
        assert preview[3] == 20.0
        s.check_out(rid_active, 20.0)
        assert db.get_reservation(rid_active)["status"] == "Completed"
        assert db.get_reservation(rid_active)["total_fee"] == 40.0
        assert {x["space_id"]: x["status"] for x in db.get_all_parking_spaces()} == {"A1": "Available", "A2": "Available"}


if __name__ == "__main__":
    original_path = database.DB_PATH
    try:
        test_legacy_migration_and_preserves_scheduled()
        test_expiration_sync_and_overdue_occupancy()
        print("Migration and Sync tests passed!")
    finally:
        database.DB_PATH = original_path
