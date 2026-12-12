import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

from Database import database
from Database.authentication import *
from Database.repository import *


def expect_error(operation):
    try:
        operation()
    except (ValueError, sqlite3.IntegrityError):
        return

    raise AssertionError("Expected operation to fail")


def run_tests():

    # Test 1: User Registration
    user_id = register(
        "Test Driver",
        "driver@test.com",
        "Driver123"
    )

    admin_id = create_admin(
        "Test Admin",
        "admin@test.com",
        "Admin123"
    )

    assert get_user(user_id)["role"] == "Driver"
    assert is_admin(admin_id)
    assert not is_admin(user_id)

    print("User Registration Test Passed!")


    # Test 2: Login
    user = login("driver@test.com", "Driver123")

    assert user["user_id"] == user_id
    assert "password_hash" not in user

    expect_error(
        lambda: login("driver@test.com", "WrongPassword")
    )

    print("Login Test Passed!")


    # Test 3: Duplicate Email
    expect_error(
        lambda: register(
            "Another Driver",
            "driver@test.com",
            "Driver456"
        )
    )

    print("Duplicate Email Test Passed!")


    # Test 4: Password Security
    stored_user = fetch_one(
        "SELECT * FROM Users WHERE user_id = ?",
        (user_id,)
    )

    assert stored_user["password_hash"] != "Driver123"

    assert verify_password(
        "Driver123",
        stored_user["password_hash"]
    )

    print("Password Security Test Passed!")


    # Test 5: Vehicle Registration
    add_vehicle(user_id, "ABC 123", "Car")

    vehicles = get_user_vehicles(user_id)

    assert len(vehicles) == 1
    assert vehicles[0]["plate_number"] == "ABC 123"

    expect_error(
        lambda: add_vehicle(user_id, "ABC 123", "Car")
    )

    print("Vehicle Database Test Passed!")


    # Test 6: Parking Spaces
    add_parking_space("A01", "Standard")
    add_parking_space("A02", "Standard")
    add_parking_space("M01", "Motorcycle")
    add_parking_space("E01", "EV Charging")

    assert len(get_all_parking_spaces()) == 4
    assert len(get_available_spaces("Standard")) == 2

    print("Parking Spaces Test Passed!")


    # Test 7: Create Reservation
    add_reservation(
        1, user_id, "ABC 123",
        "A01", "Hourly", 5, 100
    )

    reservation = get_reservation(1)

    assert reservation["status"] == "Reserved"
    assert reservation["total_fee"] == 100
    assert len(get_available_spaces("Standard")) == 1

    print("Reservation Creation Test Passed!")


    # Test 8: Database Transaction Rollback
    expect_error(
        lambda: add_reservation(
            1, user_id, "ABC 123",
            "A02", "Hourly", 5, 100
        )
    )

    assert len(get_available_spaces("Standard")) == 1
    assert get_available_spaces("Standard")[0]["space_id"] == "A02"

    print("Transaction Rollback Test Passed!")


    # Test 9: Check-in
    update_reservation_status(1, user_id, "Active")

    assert get_reservation(1)["status"] == "Active"

    space = fetch_one(
        "SELECT * FROM ParkingSpaces WHERE space_id = ?",
        ("A01",)
    )

    assert space["status"] == "Occupied"

    print("Check-in Test Passed!")


    # Test 10: Check-out
    update_reservation_status(1, user_id, "Completed")

    assert get_reservation(1)["status"] == "Completed"
    assert len(get_available_spaces("Standard")) == 2

    print("Check-out Test Passed!")


    # Test 11: Cancellation
    add_reservation(
        2, user_id, "ABC 123",
        "A02", "Daily", 5, 150
    )

    update_reservation_status(2, user_id, "Cancelled")

    assert get_reservation(2)["status"] == "Cancelled"
    assert len(get_available_spaces("Standard")) == 2

    print("Cancellation Test Passed!")


    # Test 12: Remove Parking Space
    remove_parking_space("A02")

    assert len(get_all_parking_spaces()) == 3
    assert get_reservation(2) is not None

    print("Remove Parking Space Test Passed!")


    # Test 13: Reservation History
    assert len(get_user_reservations(user_id)) == 2
    assert len(get_all_reservations()) == 2

    print("Reservation History Test Passed!")


    print("\nAll Database Integration Tests Passed!")


if __name__ == "__main__":

    original_path = database.DB_PATH

    with TemporaryDirectory() as temp_folder:

        database.DB_PATH = (
            Path(temp_folder) / "test_smartpark.db"
        )

        try:
            database.initialize_database()
            run_tests()

        finally:
            database.DB_PATH = original_path