#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

#include "../Backend/Services/VehicleRegistrationService.h"
#include "../Backend/Services/ParkingManagementService.h"
#include "../Backend/Services/ReservationService.h"

#include "../Backend/Patterns/Factory/CarFactory.h"
#include "../Backend/Patterns/Factory/MotorcycleFactory.h"
#include "../Backend/Patterns/Factory/EVFactory.h"

namespace py = pybind11;

PYBIND11_MODULE(smartpark_core, m)
{
    // ==========================
    // MODELS
    // ==========================

    py::class_<Vehicle>(m, "Vehicle")
        .def("get_plate_number", &Vehicle::getPlateNumber)
        .def("get_type", &Vehicle::getType)
        .def("get_parking_space_type",
             &Vehicle::getParkingSpaceType);

    py::class_<ParkingSpace>(m, "ParkingSpace")
        .def("get_space_id", &ParkingSpace::getSpaceId)
        .def("get_space_type", &ParkingSpace::getSpaceType)
        .def("get_status", &ParkingSpace::getStatus)
        .def("is_available", &ParkingSpace::isAvailable);

    py::class_<Reservation>(m, "Reservation")
        .def("get_reservation_id",
             &Reservation::getReservationId)
        .def("get_user_id", &Reservation::getUserId)
        .def("get_plate_number", &Reservation::getPlateNumber)
        .def("get_space_id", &Reservation::getSpaceId)
        .def("get_pricing_type", &Reservation::getPricingType)
        .def("get_duration", &Reservation::getDuration)
        .def("get_total_fee", &Reservation::getTotalFee)
        .def("get_status", &Reservation::getStatus);


    // ==========================
    // VEHICLE SERVICE
    // ==========================

    py::class_<VehicleRegistrationService>(
        m, "VehicleRegistrationService")

        .def(py::init<>())

        .def("register_vehicle",
            [](VehicleRegistrationService& service,
               int userId,
               const std::string& plate,
               const std::string& type)
            {
                if (type == "Car")
                {
                    CarFactory factory;
                    service.registerVehicle(
                        userId, plate, factory);
                }
                else if (type == "Motorcycle")
                {
                    MotorcycleFactory factory;
                    service.registerVehicle(
                        userId, plate, factory);
                }
                else if (type == "Electric Vehicle")
                {
                    EVFactory factory;
                    service.registerVehicle(
                        userId, plate, factory);
                }
                else
                {
                    throw std::invalid_argument(
                        "Invalid vehicle type");
                }
            })

        .def("vehicle_exists",
             &VehicleRegistrationService::vehicleExists)

        .def("get_vehicle",
             &VehicleRegistrationService::getVehicle,
             py::return_value_policy::reference_internal)

        .def("is_owner",
             &VehicleRegistrationService::isOwner);


    // ==========================
    // PARKING SERVICE
    // ==========================

    py::class_<ParkingManagementService>(
        m, "ParkingManagementService")

        .def(py::init<>())

        .def("add_space",
             &ParkingManagementService::addSpace)

        .def("remove_space",
             &ParkingManagementService::removeSpace)

        .def("space_exists",
             &ParkingManagementService::spaceExists)

        .def("get_space",
            [](ParkingManagementService& service,
               const std::string& id)
            {
                const auto& space = service.getSpace(id);

                py::dict result;
                result["space_id"] = space.getSpaceId();
                result["space_type"] = space.getSpaceType();
                result["status"] = space.getStatus();

                return result;
            })

        .def("get_available_spaces",
             &ParkingManagementService::getAvailableSpaces)

        .def("get_all_spaces",
             &ParkingManagementService::getAllSpaces)

        .def("get_dashboard_status",
             &ParkingManagementService::getDashboardStatus)

        .def("get_notifications",
             &ParkingManagementService::getNotifications);


    // ==========================
    // RESERVATION SERVICE
    // ==========================

    py::class_<ReservationService>(
        m, "ReservationService")

        .def(py::init<
            VehicleRegistrationService&,
            ParkingManagementService&>(),
            py::keep_alive<1, 2>(),
            py::keep_alive<1, 3>())

        .def("calculate_fee",
             &ReservationService::calculateFee)

        .def("available", &ReservationService::available)
        .def("refresh", &ReservationService::refresh)
        .def("extra_fee", &ReservationService::extraFee)
        .def("reserve_space",
             &ReservationService::reserveSpace)

        .def("cancel_reservation",
             &ReservationService::cancelReservation)

        .def("check_in",
             &ReservationService::checkIn)

        .def("check_out",
             &ReservationService::checkOut)

        .def("get_reservation",
             &ReservationService::getReservation,
             py::return_value_policy::copy)

        .def("get_user_reservations",
             &ReservationService::getUserReservations)

        .def("get_all_reservations",
             &ReservationService::getAllReservations)

        .def("restore_reservation",
             &ReservationService::restoreReservation,
             py::arg("reservation_id"),
             py::arg("user_id"),
             py::arg("plate_number"),
             py::arg("space_id"),
             py::arg("pricing_type"),
             py::arg("duration"),
             py::arg("total_fee"),
             py::arg("status"),
             py::arg("start") = 0,
             py::arg("end") = 0,
             py::arg("now") = 0,
             py::arg("sync_state") = true);
}