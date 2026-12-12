// Parent Class
#pragma once
#include "../../Models/Vehicle.h"
#include <memory>

class VehicleFactory
{
public:
    virtual std::unique_ptr<Vehicle> createVehicle(
        std::string plateNumber) const = 0;

    virtual ~VehicleFactory() = default;
};