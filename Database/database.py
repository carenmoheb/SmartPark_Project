import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).resolve().parent / "smartpark.db"

def get_connection(): # creation of database

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def _backup_database(connection, prefix):
    from contextlib import closing
    from uuid import uuid4

    backup = DB_PATH.with_name(f"{prefix}-{uuid4().hex}.db")
    with closing(sqlite3.connect(backup)) as target:
        connection.backup(target)
    return backup


def initialize_database():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Users Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL
                    CHECK(role IN ('Driver', 'Admin'))
            )
        """)

        # Vehicles Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Vehicles (
                plate_number TEXT PRIMARY KEY NOT NULL,
                user_id INTEGER NOT NULL,
                vehicle_type TEXT NOT NULL
                    CHECK(vehicle_type IN (
                        'Car',
                        'Motorcycle',
                        'Electric Vehicle'
                    )),
                FOREIGN KEY (user_id)
                    REFERENCES Users(user_id)
            )
        """)

        cursor.execute("""CREATE TABLE IF NOT EXISTS RemovedVehicles (
            plate_number TEXT PRIMARY KEY REFERENCES Vehicles(plate_number)
        )""")

        # Parking Spaces Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ParkingSpaces (
                space_id TEXT PRIMARY KEY NOT NULL,
                space_type TEXT NOT NULL
                    CHECK(space_type IN (
                        'Standard',
                        'Motorcycle',
                        'EV Charging'
                    )),
                status TEXT NOT NULL DEFAULT 'Available'
                    CHECK(status IN (
                        'Available',
                        'Reserved',
                        'Occupied'
                    )),
                is_active INTEGER NOT NULL DEFAULT 1
                    CHECK(is_active IN (0, 1))
            )
        """)

        old = [r[1] for r in cursor.execute("PRAGMA table_info(Reservations)")]
        migrate = bool(old and ("starts" not in old or "payment_method" in old))
        backed_up = False
        if migrate:
            _backup_database(connection, "smartpark-before-schedule")
            backed_up = True
            cursor.execute("BEGIN IMMEDIATE")
            cursor.execute("ALTER TABLE Reservations RENAME TO LegacyReservations")
        # Reservations Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Reservations (
                reservation_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                plate_number TEXT NOT NULL,
                space_id TEXT NOT NULL,
                pricing_type TEXT NOT NULL
                    CHECK(pricing_type IN (
                        'Hourly',
                        'Daily',
                        'Weekly', 'Monthly', 'Weekend'
                    )),
                starts INTEGER, arrival_limit INTEGER, due INTEGER,
                checked_in INTEGER, checked_out INTEGER,
                extra_fee REAL NOT NULL DEFAULT 0,
                duration REAL NOT NULL CHECK(duration > 0),
                total_fee REAL NOT NULL CHECK(total_fee >= 0),
                status TEXT NOT NULL DEFAULT 'Reserved'
                    CHECK(status IN (
                        'Reserved',
                        'Active',
                        'Completed',
                        'Cancelled'
                    )),
                FOREIGN KEY (user_id)
                    REFERENCES Users(user_id),
                FOREIGN KEY (plate_number)
                    REFERENCES Vehicles(plate_number),
                FOREIGN KEY (space_id)
                    REFERENCES ParkingSpaces(space_id)
            )
        """)

        if migrate:
            keep_cols = [
                "reservation_id", "user_id", "plate_number", "space_id",
                "pricing_type", "starts", "arrival_limit", "due",
                "checked_in", "checked_out", "extra_fee",
                "duration", "total_fee", "status",
            ]
            fields = ",".join(c for c in keep_cols if c in old)
            cursor.execute(f"INSERT INTO Reservations ({fields}) SELECT {fields} FROM LegacyReservations")
            cursor.execute("DROP TABLE LegacyReservations")

        # Safely resolve obsolete undated legacy reservations without touching valid scheduled bookings.
        legacy_open_count = cursor.execute("""
            SELECT COUNT(*) FROM Reservations
            WHERE status IN ('Active', 'Reserved')
              AND starts IS NULL
              AND arrival_limit IS NULL
              AND due IS NULL
              AND checked_in IS NULL
        """).fetchone()[0]

        if legacy_open_count > 0:
            if not backed_up:
                _backup_database(connection, "smartpark-before-legacy-cleanup")
                cursor.execute("BEGIN IMMEDIATE")
            cursor.execute("""
                UPDATE Reservations
                SET status = 'Completed'
                WHERE status = 'Active'
                  AND starts IS NULL
                  AND arrival_limit IS NULL
                  AND due IS NULL
                  AND checked_in IS NULL
            """)
            cursor.execute("""
                UPDATE Reservations
                SET status = 'Cancelled'
                WHERE status = 'Reserved'
                  AND starts IS NULL
                  AND arrival_limit IS NULL
                  AND due IS NULL
                  AND checked_in IS NULL
            """)
            cursor.execute("""
                UPDATE ParkingSpaces
                SET status = 'Available'
                WHERE is_active = 1
                  AND status != 'Available'
                  AND space_id NOT IN (
                      SELECT space_id FROM Reservations
                      WHERE status IN ('Active', 'Reserved')
                  )
            """)

        connection.commit()

        print("Database initialized successfully!")

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()