// Parent Class 
#pragma once

class PricingStrategy
{
public:
    virtual double calculateFee(double hours) const = 0;

    virtual ~PricingStrategy() = default;
};