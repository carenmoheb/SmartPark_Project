#pragma once
#include "PricingStrategy.h"
#include <memory>
#include <utility>
#include <stdexcept>

class ParkingFeeCalculator
{
private:
    std::unique_ptr<PricingStrategy> strategy;

public:
    ParkingFeeCalculator(
        std::unique_ptr<PricingStrategy> strategy)
    {
        setStrategy(std::move(strategy));
    }

    void setStrategy( // at runtime we can change the strategy
        std::unique_ptr<PricingStrategy> newStrategy)
    {
        if (!newStrategy)
        {
            throw std::invalid_argument("Invalid strategy");
        }

        strategy = std::move(newStrategy);
    }

    double calculateFee(double hours) const
    {
        if (hours < 0)
        {
            throw std::invalid_argument("Invalid duration");
        }

        return strategy->calculateFee(hours);
    }
};