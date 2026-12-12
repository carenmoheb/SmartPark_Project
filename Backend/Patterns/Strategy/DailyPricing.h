#pragma once
#include "PricingStrategy.h"
#include "../Singleton/SystemConfig.h"
#include <cmath>

class DailyPricing : public PricingStrategy
{
public:
    double calculateFee(double hours) const override
    {
        double units = std::ceil(hours / 24.0);

        return units * SystemConfig::getInstance().getDailyRate();
    }
};