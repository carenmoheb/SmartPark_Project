#pragma once
#include "Vehicle.h"

class ElectricVehicle : public Vehicle
{
public:
    ElectricVehicle(std::string plateNumber) : Vehicle(plateNumber)
    {
    }

    std::string getType() const override
    {
        return "Electric Vehicle";
    }

    std::string getParkingSpaceType() const override
    {
        return "EV Charging";
    }
};