#pragma once
#include "VehicleFactory.h"
#include "../../Models/Motorcycle.h"

class MotorcycleFactory : public VehicleFactory
{
public:
    std::unique_ptr<Vehicle> createVehicle(
        std::string plateNumber) const override
    {
        return std::make_unique<Motorcycle>(plateNumber);
    }
};