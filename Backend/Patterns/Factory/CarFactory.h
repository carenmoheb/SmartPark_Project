#pragma once
#include "VehicleFactory.h"
#include "../../Models/Car.h"

class CarFactory : public VehicleFactory
{
public:
    std::unique_ptr<Vehicle> createVehicle(
        std::string plateNumber) const override
    {
        return std::make_unique<Car>(plateNumber);
    }
};