#include <iostream>
#include <cassert>
#include <memory>
#include <stdexcept>

#include "../Backend/Patterns/Strategy/ParkingFeeCalculator.h"
#include "../Backend/Patterns/Strategy/HourlyPricing.h"
#include "../Backend/Patterns/Strategy/DailyPricing.h"
#include "../Backend/Patterns/Strategy/WeeklyPricing.h"

using namespace std;

int main()
{
    double hours = 5;

    ParkingFeeCalculator calculator(
        make_unique<HourlyPricing>()
    );

    // Test 1: Hourly Pricing
    double fee = calculator.calculateFee(hours);

    assert(fee == 100.0);

    cout << "Hourly Pricing: " << fee << " EGP" << endl;
    cout << "Test Passed!" << endl;
    cout << "------------------------" << endl;

    // Test 2: Daily Pricing
    calculator.setStrategy(
        make_unique<DailyPricing>()
    );

    fee = calculator.calculateFee(hours);

    assert(fee == 432.0);

    cout << "Daily Pricing: " << fee << " EGP" << endl;
    cout << "Test Passed!" << endl;
    cout << "------------------------" << endl;

    // Test 3: Weekly Pricing
    calculator.setStrategy(
        make_unique<WeeklyPricing>()
    );

    fee = calculator.calculateFee(hours);

    assert(fee == 2688.0);

    cout << "Weekly Pricing: " << fee << " EGP" << endl;
    cout << "Test Passed!" << endl;
    cout << "------------------------" << endl;

    // Test 4: Daily Pricing Rounding
    calculator.setStrategy(
        make_unique<DailyPricing>()
    );

    assert(calculator.calculateFee(25) == 864.0);

    cout << "Daily Rounding Test Passed!" << endl;

    // Test 5: Invalid Duration
    bool exceptionCaught = false;

    try
    {
        calculator.calculateFee(-5);
    }
    catch (const invalid_argument&)
    {
        exceptionCaught = true;
    }

    assert(exceptionCaught);

    cout << "Invalid Duration Test Passed!" << endl;

    cout << "\nAll Strategy Tests Passed!" << endl;

    return 0;
}