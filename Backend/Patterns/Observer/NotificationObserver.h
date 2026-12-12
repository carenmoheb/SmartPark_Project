#pragma once
#include "Observer.h"
#include <vector>

class NotificationObserver : public Observer
{
private:
    std::vector<std::string> notifications;

public:
    void update(const std::string& spaceId,
                const std::string& status) override
    {
        notifications.push_back(
            "Parking space " + spaceId +
            " is now " + status
        );
    }

    std::vector<std::string> getNotifications() const
    {
        return notifications;
    }
};