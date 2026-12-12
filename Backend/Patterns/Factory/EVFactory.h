#pragma once
#include "VehicleFactory.h"
#include "../../Models/ElectricVehicle.h"

class EVFactory : public VehicleFactory
{
public:
    std::unique_ptr<Vehicle> createVehicle(
        std::string plateNumber) const override
    {
        return std::make_unique<ElectricVehicle>(plateNumber);
    }
};