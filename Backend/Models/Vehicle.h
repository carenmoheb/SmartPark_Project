#pragma once
#include <string>

class Vehicle
{
protected:
    std::string plateNumber;

public:
    Vehicle(std::string plateNumber)
    {
        this->plateNumber = plateNumber;
    }

    std::string getPlateNumber() const
    {
        return plateNumber;
    }

    virtual std::string getType() const = 0;

    virtual std::string getParkingSpaceType() const = 0;

    virtual ~Vehicle() = default;
};