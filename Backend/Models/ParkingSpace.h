// // Concrete Subject
// #pragma once
// #include <string>
// #include <stdexcept>
// #include "../Patterns/Observer/Subject.h"

// class ParkingSpace : public Subject
// {
// private:
//     std::string spaceId;
//     std::string status;

// public:
//     ParkingSpace(std::string id)
//     {
//         spaceId = id;
//         status = "Available";
//     }

//     std::string getSpaceId() const
//     {
//         return spaceId;
//     }

//     std::string getStatus() const
//     {
//         return status;
//     }

//     void setStatus(const std::string& newStatus)
//     {
//         if (newStatus != "Available" &&
//             newStatus != "Reserved" &&
//             newStatus != "Occupied")
//         {
//             throw std::invalid_argument("Invalid status");
//         }

//         if (status != newStatus)
//         {
//             status = newStatus;
//             notify(spaceId, status);
//         }
//     }
// };

#pragma once
#include <string>
#include <stdexcept>
#include "../Patterns/Observer/Subject.h"

class ParkingSpace : public Subject
{
private:
    std::string spaceId;
    std::string spaceType;
    std::string status;

public:
    ParkingSpace(std::string id,
                 std::string type = "Standard")
    {
        if (type != "Standard" &&
            type != "Motorcycle" &&
            type != "EV Charging")
        {
            throw std::invalid_argument("Invalid parking type");
        }

        spaceId = id;
        spaceType = type;
        status = "Available";
    }

    std::string getSpaceId() const
    {
        return spaceId;
    }

    std::string getSpaceType() const
    {
        return spaceType;
    }

    std::string getStatus() const
    {
        return status;
    }

    bool isAvailable() const
    {
        return status == "Available";
    }

    void setStatus(const std::string& newStatus)
    {
        if (newStatus != "Available" &&
            newStatus != "Reserved" &&
            newStatus != "Occupied")
        {
            throw std::invalid_argument("Invalid status");
        }

        if (status != newStatus)
        {
            status = newStatus;
            notify(spaceId, status);
        }
    }
};