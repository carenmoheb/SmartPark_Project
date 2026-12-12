#pragma once
#include <string>

class Observer
{
public:
    virtual void update(
        const std::string& spaceId,
        const std::string& status) = 0;

    virtual ~Observer() = default;
};