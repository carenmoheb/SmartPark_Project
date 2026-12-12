#include <iostream>
#include <cassert>

#include "../Backend/Patterns/Singleton/SystemConfig.h"
#include "../Backend/Patterns/Strategy/HourlyPricing.h"
#include "../Backend/Patterns/Strategy/DailyPricing.h"
#include "../Backend/Patterns/Strategy/WeeklyPricing.h"

using namespace std;

int main()
{
    SystemConfig& config1 = SystemConfig::getInstance();
    SystemConfig& config2 = SystemConfig::getInstance();

    // Test 1: Same Instance
    assert(&config1 == &config2);

    cout << "First Instance Address: " << &config1 << endl;
    cout << "Second Instance Address: " << &config2 << endl;

    cout << "Single Instance Test Passed!" << endl;

    // Test 2: Configuration Values
    assert(config1.getParkingName() == "SmartPark");
    assert(config1.getHourlyRate() == 20.0);
    assert(config1.getDailyRate() == 432.0);
    assert(config1.getWeeklyRate() == 2688.0);

    cout << "Configuration Test Passed!" << endl;

    // Test 3: Strategy Integration
    HourlyPricing hourly;
    DailyPricing daily;
    WeeklyPricing weekly;

    assert(hourly.calculateFee(5) == 100.0);
    assert(daily.calculateFee(5) == 432.0);
    assert(weekly.calculateFee(5) == 2688.0);

    cout << "Strategy Integration Test Passed!" << endl;

    cout << "\nAll Singleton Tests Passed!" << endl;

    return 0;
}