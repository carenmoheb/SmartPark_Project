#pragma once
#include <string>
#include <stdexcept>

class Reservation
{
private:
    int reservationId;
    int userId;
    std::string plateNumber;
    std::string spaceId;
    std::string pricingType;
    double duration;
    double totalFee;
    std::string status;

public:
    Reservation(int reservationId,
                int userId,
                std::string plateNumber,
                std::string spaceId,
                std::string pricingType,
                double duration,
                double totalFee)
    {
        if (duration <= 0 || totalFee < 0)
        {
            throw std::invalid_argument(
                "Invalid reservation details");
        }

        this->reservationId = reservationId;
        this->userId = userId;
        this->plateNumber = plateNumber;
        this->spaceId = spaceId;
        this->pricingType = pricingType;
        this->duration = duration;
        this->totalFee = totalFee;

        status = "Reserved";
    }

    int getReservationId() const
    {
        return reservationId;
    }

    int getUserId() const
    {
        return userId;
    }

    std::string getPlateNumber() const
    {
        return plateNumber;
    }

    std::string getSpaceId() const
    {
        return spaceId;
    }

    std::string getPricingType() const
    {
        return pricingType;
    }

    double getDuration() const
    {
        return duration;
    }

    double getTotalFee() const
    {
        return totalFee;
    }

    std::string getStatus() const
    {
        return status;
    }

    void addExtra(double amount) { totalFee += amount; }

    void setStatus(const std::string& newStatus)
    {
        if (newStatus != "Reserved" &&
            newStatus != "Active" &&
            newStatus != "Completed" &&
            newStatus != "Cancelled")
        {
            throw std::invalid_argument(
                "Invalid reservation status");
        }

        status = newStatus;
    }
};