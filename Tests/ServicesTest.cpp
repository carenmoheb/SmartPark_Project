#include <iostream>
#include <cassert>
#include <stdexcept>

#include "../Backend/Services/VehicleRegistrationService.h"
#include "../Backend/Services/ParkingManagementService.h"
#include "../Backend/Services/ReservationService.h"

#include "../Backend/Patterns/Factory/CarFactory.h"
#include "../Backend/Patterns/Factory/MotorcycleFactory.h"
#include "../Backend/Patterns/Factory/EVFactory.h"

using namespace std;

// Helper function for testing invalid operations
template <typename Function>
void expectError(Function operation)
{
    bool rejected = false;

    try
    {
        operation();
    }
    catch (const invalid_argument&)
    {
        rejected = true;
    }

    assert(rejected);
}

int main()
{
    VehicleRegistrationService vehicleService;
    ParkingManagementService parkingService;

    ReservationService reservationService(
        vehicleService, parkingService);

    CarFactory carFactory;
    MotorcycleFactory motorcycleFactory;
    EVFactory evFactory;

    // =====================================
    // Test 1: Vehicle Registration
    // =====================================

    vehicleService.registerVehicle(101, "ABC 123", carFactory);
    vehicleService.registerVehicle(102, "XYZ 456", motorcycleFactory);
    vehicleService.registerVehicle(103, "EV 789", evFactory);

    assert(vehicleService.vehicleExists("ABC 123"));
    assert(vehicleService.getVehicle("ABC 123").getType() == "Car");
    assert(vehicleService.getVehicle("XYZ 456").getType() == "Motorcycle");
    assert(vehicleService.getVehicle("EV 789").getType() == "Electric Vehicle");

    assert(vehicleService.isOwner(101, "ABC 123"));
    assert(!vehicleService.isOwner(102, "ABC 123"));

    expectError([&]()
    {
        vehicleService.registerVehicle(102, "ABC 123", carFactory);
    });

    cout << "Vehicle Registration Tests Passed!" << endl;

    // =====================================
    // Test 2: Parking Management
    // =====================================

    parkingService.addSpace("A01", "Standard");
    parkingService.addSpace("A02", "Standard");
    parkingService.addSpace("M01", "Motorcycle");
    parkingService.addSpace("E01", "EV Charging");

    assert(parkingService.getAllSpaces().size() == 4);
    assert(parkingService.getAvailableSpaces("Standard").size() == 2);
    assert(parkingService.getDashboardStatus("A01") == "Available");

    expectError([&]()
    {
        parkingService.addSpace("A01", "Standard");
    });

    cout << "Parking Management Tests Passed!" << endl;

    // =====================================
    // Test 3: Pricing Strategy & Singleton
    // =====================================

    assert(reservationService.calculateFee("Hourly", 5) == 100.0);
    assert(reservationService.calculateFee("Daily", 5) == 432.0);
    assert(reservationService.calculateFee("Weekly", 5) == 2688.0);
    assert(reservationService.calculateFee("Daily", 25) == 864.0);

    expectError([&]()
    {
        reservationService.calculateFee("Hourly", -2);
    });

    expectError([&]()
    {
        reservationService.calculateFee("Invalid", 5);
    });

    cout << "Pricing Tests Passed!" << endl;

    // =====================================
    // Test 4: Create Reservation
    // =====================================

    int reservationId = reservationService.reserveSpace(
        101, "ABC 123", "A01", "Hourly", 5);

    assert(reservationService.getReservation(reservationId)
           .getStatus() == "Reserved");

    assert(reservationService.getReservation(reservationId)
           .getTotalFee() == 100.0);

    assert(parkingService.getSpace("A01").getStatus() == "Reserved");
    assert(parkingService.getAvailableSpaces("Standard").size() == 1);

    cout << "Reservation Creation Test Passed!" << endl;

    // =====================================
    // Test 5: Invalid Reservations
    // =====================================

    // Wrong vehicle owner
    expectError([&]()
    {
        reservationService.reserveSpace(
            102, "ABC 123", "A02", "Hourly", 3);
    });

    // Already reserved space
    expectError([&]()
    {
        reservationService.reserveSpace(
            101, "ABC 123", "A01", "Hourly", 3);
    });

    // Incompatible vehicle and parking type
    expectError([&]()
    {
        reservationService.reserveSpace(
            102, "XYZ 456", "A02", "Hourly", 3);
    });

    // Multiple reservations for the same vehicle
    expectError([&]()
    {
        reservationService.reserveSpace(
            101, "ABC 123", "A02", "Hourly", 3);
    });

    // Unauthorized reservation access
    expectError([&]()
    {
        reservationService.cancelReservation(reservationId, 102);
    });

    // Cannot remove reserved parking space
    expectError([&]()
    {
        parkingService.removeSpace("A01");
    });

    cout << "Reservation Validation Tests Passed!" << endl;

    // =====================================
    // Test 6: Check-in
    // =====================================

    reservationService.checkIn(reservationId, 101);

    assert(reservationService.getReservation(reservationId)
           .getStatus() == "Active");

    assert(parkingService.getSpace("A01").getStatus() == "Occupied");

    expectError([&]()
    {
        reservationService.cancelReservation(reservationId, 101);
    });

    cout << "Check-in Test Passed!" << endl;

    // =====================================
    // Test 7: Check-out
    // =====================================

    reservationService.checkOut(reservationId, 101);

    assert(reservationService.getReservation(reservationId)
           .getStatus() == "Completed");

    assert(parkingService.getSpace("A01").isAvailable());

    cout << "Check-out Test Passed!" << endl;

    // =====================================
    // Test 8: Cancellation
    // =====================================

    int secondReservation = reservationService.reserveSpace(
        102, "XYZ 456", "M01", "Daily", 5);

    reservationService.cancelReservation(secondReservation, 102);

    assert(reservationService.getReservation(secondReservation)
           .getStatus() == "Cancelled");

    assert(parkingService.getSpace("M01").isAvailable());

    cout << "Cancellation Test Passed!" << endl;

    // =====================================
    // Test 9: Observer Integration
    // =====================================

    assert(parkingService.getDashboardStatus("A01") == "Available");
    assert(parkingService.getDashboardStatus("M01") == "Available");

    assert(parkingService.getNotifications().size() == 5);

    cout << "Observer Integration Test Passed!" << endl;

    // =====================================
    // Test 10: Reservation History
    // =====================================

    assert(reservationService.getAllReservations().size() == 2);
    assert(reservationService.getUserReservations(101).size() == 1);
    assert(reservationService.getUserReservations(102).size() == 1);

    cout << "Reservation History Test Passed!" << endl;

    // =====================================
    // Test 11: Remove Parking Space
    // =====================================

    parkingService.removeSpace("A02");

    assert(!parkingService.spaceExists("A02"));
    assert(parkingService.getDashboardStatus("A02") == "Unknown");

    cout << "Remove Parking Space Test Passed!" << endl;

    cout << "\nAll Backend Integration Tests Passed!" << endl;

    return 0;
}