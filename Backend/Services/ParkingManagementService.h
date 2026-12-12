#pragma once
#include <map>
#include <vector>
#include <memory>
#include <string>
#include <stdexcept>

#include "../Models/ParkingSpace.h"
#include "../Patterns/Observer/DashboardObserver.h"
#include "../Patterns/Observer/NotificationObserver.h"

class ParkingManagementService
{
private:
    std::map<std::string, std::shared_ptr<ParkingSpace>> spaces;

    std::shared_ptr<DashboardObserver> dashboard =
        std::make_shared<DashboardObserver>();

    std::shared_ptr<NotificationObserver> notifications =
        std::make_shared<NotificationObserver>();

public:
    bool spaceExists(const std::string& spaceId) const
    {
        return spaces.find(spaceId) != spaces.end();
    }

    void addSpace(const std::string& spaceId,
                  const std::string& spaceType)
    {
        if (spaceId.empty())
        {
            throw std::invalid_argument("Invalid space ID");
        }

        if (spaceExists(spaceId))
        {
            throw std::invalid_argument("Space already exists");
        }

        auto space = std::make_shared<ParkingSpace>(
            spaceId, spaceType);

        space->registerObserver(dashboard);
        space->registerObserver(notifications);

        spaces[spaceId] = space;

        dashboard->update(spaceId, space->getStatus());
    }

    ParkingSpace& getSpace(const std::string& spaceId)
    {
        if (!spaceExists(spaceId))
        {
            throw std::invalid_argument("Space not found");
        }

        return *spaces.at(spaceId);
    }

    void removeSpace(const std::string& spaceId)
    {
        if (!getSpace(spaceId).isAvailable())
        {
            throw std::invalid_argument(
                "Cannot remove reserved or occupied space");
        }

        spaces.erase(spaceId);
        dashboard->removeSpace(spaceId);
    }

    std::vector<std::string> getAvailableSpaces(
        const std::string& spaceType) const
    {
        std::vector<std::string> availableSpaces;

        for (const auto& item : spaces)
        {
            if (item.second->isAvailable() &&
                item.second->getSpaceType() == spaceType)
            {
                availableSpaces.push_back(item.first);
            }
        }

        return availableSpaces;
    }

    std::vector<std::string> getAllSpaces() const
    {
        std::vector<std::string> allSpaces;

        for (const auto& item : spaces)
        {
            allSpaces.push_back(item.first);
        }

        return allSpaces;
    }

    std::string getDashboardStatus(
        const std::string& spaceId) const
    {
        return dashboard->getSpaceStatus(spaceId);
    }

    std::vector<std::string> getNotifications() const
    {
        return notifications->getNotifications();
    }
};