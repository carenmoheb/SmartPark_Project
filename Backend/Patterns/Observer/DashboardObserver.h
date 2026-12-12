#pragma once
#include "Observer.h"
#include <map>

class DashboardObserver : public Observer
{
private:
    std::map<std::string, std::string> spaces;

public:
    void update(const std::string& spaceId,
                const std::string& status) override
    {
        spaces[spaceId] = status;
    }

    std::string getSpaceStatus(
        const std::string& spaceId) const
    {
        auto it = spaces.find(spaceId);

        if (it != spaces.end())
        {
            return it->second;
        }

        return "Unknown";
    }
    void removeSpace(const std::string& spaceId)
{
    spaces.erase(spaceId);
}
};