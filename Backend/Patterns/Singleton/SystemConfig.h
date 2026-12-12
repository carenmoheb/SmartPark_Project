#pragma once
#include <string>

class SystemConfig
{
private:
    std::string parkingName = "SmartPark";

    double hourlyRate = 20.0;
    SystemConfig() = default;

public:
    SystemConfig(const SystemConfig&) = delete;

    SystemConfig& operator=(const SystemConfig&) = delete;

    static SystemConfig& getInstance()
    {
        static SystemConfig instance;
        return instance;
    }

    std::string getParkingName() const
    {
        return parkingName;
    }

    double getHourlyRate() const
    {
        return hourlyRate;
    }

    double getDailyRate() const { return hourlyRate * 24 * 90 / 100; }
    double getWeeklyRate() const { return hourlyRate * 168 * 80 / 100; }
    double getMonthlyRate() const { return hourlyRate * 720 * 70 / 100; }
};
