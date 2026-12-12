#pragma once
#include "Vehicle.h"

class Motorcycle : public Vehicle
{
public:
    Motorcycle(std::string plateNumber) : Vehicle(plateNumber)
    {
    }

    std::string getType() const override
    {
        return "Motorcycle";
    }

    std::string getParkingSpaceType() const override
    {
        return "Motorcycle";
    }
};