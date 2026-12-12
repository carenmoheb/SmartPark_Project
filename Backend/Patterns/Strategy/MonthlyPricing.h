#pragma once
#include "PricingStrategy.h"
#include "../Singleton/SystemConfig.h"
#include <cmath>

class MonthlyPricing : public PricingStrategy
{
public:
    double calculateFee(double hours) const override
    {
        double units = std::ceil(hours / 720.0);

        return units * SystemConfig::getInstance().getMonthlyRate();
    }
};