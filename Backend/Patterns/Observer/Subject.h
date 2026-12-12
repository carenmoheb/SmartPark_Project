#pragma once
#include "Observer.h"
#include <vector>
#include <algorithm>
#include <memory>

class Subject
{
private:
    std::vector<std::shared_ptr<Observer>> observers;

public:
    void registerObserver(std::shared_ptr<Observer> observer)
    {
        if (observer &&
            std::find(observers.begin(), observers.end(),
                      observer) == observers.end())
        {
            observers.push_back(observer);
        }
    }

    void removeObserver(std::shared_ptr<Observer> observer)
    {
        observers.erase(
            std::remove(observers.begin(),
                        observers.end(), observer),
            observers.end()
        );
    }

    void notify(const std::string& spaceId,
                const std::string& status)
    {
        for (const auto& observer : observers)
        {
            observer->update(spaceId, status);
        }
    }

    virtual ~Subject() = default;
};