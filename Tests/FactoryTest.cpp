#include <iostream>
#include <cassert>
#include "../Backend/Patterns/Factory/CarFactory.h"
#include "../Backend/Patterns/Factory/MotorcycleFactory.h"
#include "../Backend/Patterns/Factory/EVFactory.h"

using namespace std;

void testFactory(const VehicleFactory& factory,
                 string plateNumber,
                 string expectedType,
                 string expectedParking)
{
    auto vehicle = factory.createVehicle(plateNumber);

    assert(vehicle != nullptr);
    assert(vehicle->getPlateNumber() == plateNumber);
    assert(vehicle->getType() == expectedType);
    assert(vehicle->getParkingSpaceType() == expectedParking);

    cout << "Vehicle Type: " << vehicle->getType() << endl;
    cout << "Plate Number: " << vehicle->getPlateNumber() << endl;
    cout << "Parking Space: " << vehicle->getParkingSpaceType() << endl;
    cout << "Test Passed!" << endl;
    cout << "------------------------" << endl;
}

int main()
{
    CarFactory carFactory;
    MotorcycleFactory motorcycleFactory;
    EVFactory evFactory;

    testFactory(carFactory, "ABC 123", "Car", "Standard");

    testFactory(motorcycleFactory, "XYZ 456",
                "Motorcycle", "Motorcycle");

    testFactory(evFactory, "EV 789",
                "Electric Vehicle", "EV Charging");

    cout << "All Factory Tests Passed!" << endl;

    return 0;
}