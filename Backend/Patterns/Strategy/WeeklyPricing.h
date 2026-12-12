#pragma once
#include "PricingStrategy.h"
#include "../Singleton/SystemConfig.h"
#include <cmath>

class WeeklyPricing : public PricingStrategy
{
public:
    double calculateFee(double hours) const override
    {
        double units = std::ceil(hours / 168.0);

        return units * SystemConfig::getInstance().getWeeklyRate();
    }
};