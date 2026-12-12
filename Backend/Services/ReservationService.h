#pragma once
#include <map>
#include <vector>
#include <memory>
#include <string>
#include <stdexcept>
#include <cmath>

#include "../Models/Reservation.h"
#include "VehicleRegistrationService.h"
#include "ParkingManagementService.h"

#include "../Patterns/Strategy/ParkingFeeCalculator.h"
#include "../Patterns/Strategy/HourlyPricing.h"
#include "../Patterns/Strategy/DailyPricing.h"
#include "../Patterns/Strategy/WeeklyPricing.h"
#include "../Patterns/Strategy/MonthlyPricing.h"

class ReservationService
{
private:
    VehicleRegistrationService& vehicleService;
    ParkingManagementService& parkingService;

    std::map<int, Reservation> reservations;

    struct Window { long long start, end; };
    std::map<int, Window> windows;
    int nextReservationId = 1;

    Reservation& getMutableReservation(int reservationId,
                                       int userId)
    {
        auto it = reservations.find(reservationId);

        if (it == reservations.end())
        {
            throw std::invalid_argument(
                "Reservation not found");
        }

        if (it->second.getUserId() != userId)
        {
            throw std::invalid_argument(
                "Unauthorized reservation access");
        }

        return it->second;
    }

public:
    ReservationService(
        VehicleRegistrationService& vehicleService,
        ParkingManagementService& parkingService)
        : vehicleService(vehicleService),
          parkingService(parkingService)
    {
    }

    // Calculate parking fee using Strategy Pattern
    double calculateFee(const std::string& pricingType,
                        double duration) const
    {
        if (!std::isfinite(duration) || duration <= 0)
        {
            throw std::invalid_argument("Invalid duration");
        }

        std::unique_ptr<PricingStrategy> strategy;

        if (pricingType == "Hourly")
        {
            strategy = std::make_unique<HourlyPricing>();
        }
        else if (pricingType == "Daily")
        {
            strategy = std::make_unique<DailyPricing>();
        }
        else if (pricingType == "Monthly")
            strategy = std::make_unique<MonthlyPricing>();
        else if (pricingType == "Weekly")
        {
            strategy = std::make_unique<WeeklyPricing>();
        }
        else
        {
            throw std::invalid_argument("Invalid pricing type");
        }

        ParkingFeeCalculator calculator(std::move(strategy));

        return calculator.calculateFee(duration);
    }

    // Epoch seconds. Zero end denotes a legacy booking without a known deadline.
    bool available(const std::string& plate, const std::string& space,
                   long long start, long long end, long long now, int ignore) const
    {
        for (const auto& [id, r] : reservations) {
            if (id == ignore || (r.getSpaceId()!=space && r.getPlateNumber()!=plate))
                continue;
            if (r.getStatus()!="Reserved" && r.getStatus()!="Active") continue;
            const auto w = windows.at(id);
            if (r.getStatus()=="Reserved" && now > 0 && w.end > 0 && w.end <= now)
                continue;
            if (!w.end || !end || (w.start < end && start < w.end) ||
                (r.getStatus()=="Active" && (ignore || w.end<=now)))
                return false;
        }
        return true;
    }

    void refresh(long long now)
    {
        std::map<std::string, std::string> states;
        for (const auto& id : parkingService.getAllSpaces()) states[id]="Available";
        for (const auto& [id,r] : reservations) {
            if (!parkingService.spaceExists(r.getSpaceId())) continue;
            const auto w = windows.at(id);
            if (r.getStatus()=="Active") states[r.getSpaceId()]="Occupied";
            else if (r.getStatus()=="Reserved" &&
                     (now == 0 || (w.start > 0 && w.start <= now && (!w.end || now < w.end)))
                     && states[r.getSpaceId()]=="Available")
                states[r.getSpaceId()]="Reserved";
        }
        for (const auto& [id,status] : states) {
            auto& space=parkingService.getSpace(id);
            if (space.getStatus()!=status) space.setStatus(status);
        }
    }

    double extraFee(long long due, long long actual) const {
        if (!due || actual<=due) return 0;
        return calculateFee("Hourly", std::ceil((actual-due)/3600.0));
    }

    // Create reservation
    int reserveSpace(int userId,
                     const std::string& plateNumber,
                     const std::string& spaceId,
                     const std::string& pricingType,
                     double duration, long long start=0, long long end=0, long long now=0)
    {
        // Check vehicle ownership
        if (!vehicleService.isOwner(userId, plateNumber))
        {
            throw std::invalid_argument(
                "Vehicle does not belong to user");
        }

        const Vehicle& vehicle =
            vehicleService.getVehicle(plateNumber);

        ParkingSpace& space =
            parkingService.getSpace(spaceId);

        // Check vehicle compatibility
        if (vehicle.getParkingSpaceType() !=
            space.getSpaceType())
        {
            throw std::invalid_argument(
                "Incompatible parking space");
        }

        if (!available(plateNumber,spaceId,start,end,now,0))
            throw std::invalid_argument("Space or vehicle already booked at this time");

        double fee = calculateFee(pricingType, duration);

        int reservationId = nextReservationId++;

        Reservation reservation(
            reservationId,
            userId,
            plateNumber,
            spaceId,
            pricingType,
            duration,
            fee
        );

        reservations.emplace(reservationId, reservation);

        windows[reservationId]={start,end};
        refresh(now);

        return reservationId;
    }

    // Cancel reservation
    void cancelReservation(int reservationId, int userId, long long now=0)
    {
        Reservation& reservation =
            getMutableReservation(reservationId, userId);

        if (reservation.getStatus() != "Reserved")
        {
            throw std::invalid_argument(
                "Only reserved bookings can be cancelled");
        }

        reservation.setStatus("Cancelled");
        refresh(now);
    }

    // Check-in
    void checkIn(int reservationId, int userId, long long now=0, long long due=0)
    {
        Reservation& reservation =
            getMutableReservation(reservationId, userId);

        if (reservation.getStatus() != "Reserved")
        {
            throw std::invalid_argument(
                "Invalid check-in");
        }

        auto& w=windows.at(reservationId);
        if (now<w.start || (w.end && now>=w.end) ||
            !available(reservation.getPlateNumber(),reservation.getSpaceId(),
                       now,due,now,reservationId))
            throw std::invalid_argument("Outside booking window or still occupied");
        w={now,due};
        reservation.setStatus("Active");
        refresh(now);
    }

    // Check-out
    void checkOut(int reservationId, int userId, long long now=0)
    {
        Reservation& reservation =
            getMutableReservation(reservationId, userId);

        if (reservation.getStatus() != "Active")
        {
            throw std::invalid_argument(
                "Invalid check-out");
        }

        reservation.addExtra(extraFee(windows.at(reservationId).end, now));
        reservation.setStatus("Completed");
        refresh(now);
    }

    // Get reservation details
    const Reservation& getReservation(int reservationId) const
    {
        auto it = reservations.find(reservationId);

        if (it == reservations.end())
        {
            throw std::invalid_argument(
                "Reservation not found");
        }

        return it->second;
    }

    // Get user's reservations
    std::vector<Reservation> getUserReservations(
        int userId) const
    {
        std::vector<Reservation> result;

        for (const auto& item : reservations)
        {
            if (item.second.getUserId() == userId)
            {
                result.push_back(item.second);
            }
        }

        return result;
    }

    // Get all reservations
    std::vector<Reservation> getAllReservations() const
    {
        std::vector<Reservation> result;

        for (const auto& item : reservations)
        {
            result.push_back(item.second);
        }

        return result;
    }
    void restoreReservation(
    int reservationId,
    int userId,
    const std::string& plateNumber,
    const std::string& spaceId,
    const std::string& pricingType,
    double duration,
    double totalFee,
    const std::string& status, long long start=0, long long end=0, long long now=0,
    bool syncState=true)
{
    Reservation reservation(
        reservationId,
        userId,
        plateNumber,
        spaceId,
        pricingType,
        duration,
        totalFee
    );

    reservation.setStatus(status);

    reservations.emplace(reservationId, reservation);

    if (reservationId >= nextReservationId)
        nextReservationId = reservationId + 1;

    windows[reservationId]={start,end};
    if (syncState)
        refresh(now);
}
};
