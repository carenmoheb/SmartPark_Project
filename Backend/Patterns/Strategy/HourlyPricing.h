// #pragma once
// #include "PricingStrategy.h"

// class HourlyPricing : public PricingStrategy
// {
// public:
//     double calculateFee(double hours) const override
//     {
//         return hours * 20.0;
//     }
// };

#pragma once
#include "PricingStrategy.h"
#include "../Singleton/SystemConfig.h"

class HourlyPricing : public PricingStrategy
{
public:
    double calculateFee(double hours) const override
    {
        return hours * SystemConfig::getInstance().getHourlyRate();
    }
};