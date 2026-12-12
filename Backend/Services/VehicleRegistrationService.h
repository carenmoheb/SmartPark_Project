#pragma once
#include <map>
#include <memory>
#include <string>
#include <stdexcept>

#include "../Patterns/Factory/VehicleFactory.h"

class VehicleRegistrationService
{
private:
    std::map<std::string, std::unique_ptr<Vehicle>> vehicles;

    std::map<std::string, int> vehicleOwners;

public:
    void registerVehicle(
        int userId,
        const std::string& plateNumber,
        const VehicleFactory& factory)
    {
        if (plateNumber.empty())
        {
            throw std::invalid_argument(
                "Plate number cannot be empty");
        }

        if (vehicles.find(plateNumber) != vehicles.end())
        {
            throw std::invalid_argument(
                "Vehicle already registered");
        }

        vehicles[plateNumber] =
            factory.createVehicle(plateNumber);

        vehicleOwners[plateNumber] = userId;
    }

    bool vehicleExists(
        const std::string& plateNumber) const
    {
        return vehicles.find(plateNumber) != vehicles.end();
    }

    const Vehicle& getVehicle(
        const std::string& plateNumber) const
    {
        if (!vehicleExists(plateNumber))
        {
            throw std::invalid_argument(
                "Vehicle not found");
        }

        return *vehicles.at(plateNumber);
    }

    bool isOwner(
        int userId,
        const std::string& plateNumber) const
    {
        auto it = vehicleOwners.find(plateNumber);

        return it != vehicleOwners.end() &&
               it->second == userId;
    }
};