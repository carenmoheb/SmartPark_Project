from contextlib import closing
from Database.database import get_connection


# INSERT, UPDATE, DELETE
def execute_query(query, parameters=()):
    with closing(get_connection()) as connection:
        with connection:
            cursor = connection.execute(query, parameters)
            return cursor.lastrowid


# SELECT one record
def fetch_one(query, parameters=()):
    with closing(get_connection()) as connection:
        cursor = connection.execute(query, parameters)
        row = cursor.fetchone()

        return dict(row) if row else None


# SELECT multiple records
def fetch_all(query, parameters=()):
    with closing(get_connection()) as connection:
        cursor = connection.execute(query, parameters)

        return [dict(row) for row in cursor.fetchall()]

    # ==========================
# VEHICLE OPERATIONS
# ==========================

def add_vehicle(user_id, plate_number, vehicle_type):
    with closing(get_connection()) as con, con:
        restored = con.execute("""DELETE FROM RemovedVehicles WHERE plate_number=?
            AND EXISTS (SELECT 1 FROM Vehicles WHERE plate_number=? AND user_id=?)""",
            (plate_number, plate_number, user_id))
        if restored.rowcount:
            con.execute("UPDATE Vehicles SET vehicle_type=? WHERE plate_number=?",
                        (vehicle_type, plate_number))
        else:
            con.execute("INSERT INTO Vehicles(user_id,plate_number,vehicle_type) VALUES(?,?,?)",
                        (user_id,plate_number,vehicle_type))


def remove_vehicle(user_id, plate):
    with closing(get_connection()) as con, con:
        con.execute("BEGIN IMMEDIATE")
        if not con.execute("""SELECT 1 FROM Vehicles WHERE user_id=? AND plate_number=?
                AND plate_number NOT IN (SELECT plate_number FROM RemovedVehicles)""",
                (user_id, plate)).fetchone():
            raise ValueError("Select one of your registered vehicles.")
        if con.execute("""SELECT 1 FROM Reservations WHERE plate_number=?
                AND status IN ('Active','Reserved')""", (plate,)).fetchone():
            raise ValueError("Cancel this vehicle's bookings or check out before removing it.")
        con.execute("INSERT INTO RemovedVehicles VALUES (?)", (plate,))


def get_user_vehicles(user_id):
    return fetch_all("""SELECT * FROM Vehicles WHERE user_id=?
        AND plate_number NOT IN (SELECT plate_number FROM RemovedVehicles)""", (user_id,))


def get_all_vehicles():
    return fetch_all("""SELECT * FROM Vehicles WHERE plate_number NOT IN
        (SELECT plate_number FROM RemovedVehicles)""")


def add_parking_space(space_id, space_type):
    execute_query("""
        INSERT INTO ParkingSpaces
        (space_id, space_type)
        VALUES (?, ?)
    """, (space_id, space_type))


def get_all_parking_spaces():
    return fetch_all("""
        SELECT * FROM ParkingSpaces
        WHERE is_active = 1
    """)


def get_available_spaces(space_type):
    return fetch_all("""
        SELECT * FROM ParkingSpaces
        WHERE space_type = ?
        AND status = 'Available'
        AND is_active = 1
    """, (space_type,))


def remove_parking_space(space_id):
    with closing(get_connection()) as connection:
        with connection:
            cursor = connection.execute("""
                UPDATE ParkingSpaces
                SET is_active = 0
                WHERE space_id = ?
                AND status = 'Available'
                AND is_active = 1
            """, (space_id,))

            if cursor.rowcount != 1:
                raise ValueError("Cannot remove parking space")


# ==========================
# RESERVATION OPERATIONS
# ==========================

def add_reservation(reservation_id, user_id,
                    plate_number, space_id,
                    pricing_type, duration, total_fee):

    with closing(get_connection()) as connection:
        with connection:

            cursor = connection.execute("""
                UPDATE ParkingSpaces
                SET status = 'Reserved'
                WHERE space_id = ?
                AND status = 'Available'
                AND is_active = 1
            """, (space_id,))

            if cursor.rowcount != 1:
                raise ValueError("Parking space unavailable")

            connection.execute("""
                INSERT INTO Reservations
                (reservation_id, user_id, plate_number,
                 space_id, pricing_type, duration,
                 total_fee, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'Reserved')
            """, (
                reservation_id,
                user_id,
                plate_number,
                space_id,
                pricing_type,
                duration,
                total_fee
            ))


def get_user_reservations(user_id):
    return fetch_all("""
        SELECT * FROM Reservations
        WHERE user_id = ?
    """, (user_id,))


def get_all_reservations():
    return fetch_all("SELECT * FROM Reservations")


def get_reservation(reservation_id):
    return fetch_one("""
        SELECT * FROM Reservations
        WHERE reservation_id = ?
    """, (reservation_id,))


def update_reservation_status(reservation_id,
                              user_id, new_status):

    transitions = {
        "Active": ("Reserved", "Reserved", "Occupied"),
        "Completed": ("Active", "Occupied", "Available"),
        "Cancelled": ("Reserved", "Reserved", "Available")
    }

    if new_status not in transitions:
        raise ValueError("Invalid reservation status")

    old_status, old_space_status, new_space_status = (
        transitions[new_status]
    )

    with closing(get_connection()) as connection:
        with connection:

            cursor = connection.execute("""
                UPDATE Reservations
                SET status = ?
                WHERE reservation_id = ?
                AND user_id = ?
                AND status = ?
            """, (
                new_status,
                reservation_id,
                user_id,
                old_status
            ))

            if cursor.rowcount != 1:
                raise ValueError("Invalid reservation operation")

            cursor = connection.execute("""
                UPDATE ParkingSpaces
                SET status = ?
                WHERE space_id = (
                    SELECT space_id FROM Reservations
                    WHERE reservation_id = ?
                )
                AND status = ?
                AND is_active = 1
            """, (
                new_space_status,
                reservation_id,
                old_space_status
            ))

            if cursor.rowcount != 1:
                raise ValueError("Invalid parking space status")