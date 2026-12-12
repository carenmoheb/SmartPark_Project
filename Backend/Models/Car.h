#pragma once
#include "Vehicle.h"

class Car : public Vehicle
{
public:
    Car(std::string plateNumber) : Vehicle(plateNumber)
    {
    }

    std::string getType() const override
    {
        return "Car";
    }

    std::string getParkingSpaceType() const override
    {
        return "Standard";
    }
};