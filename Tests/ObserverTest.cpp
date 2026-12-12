#include <iostream>
#include <cassert>
#include <memory>

#include "../Backend/Models/ParkingSpace.h"
#include "../Backend/Patterns/Observer/DashboardObserver.h"
#include "../Backend/Patterns/Observer/NotificationObserver.h"

using namespace std;

int main()
{
    ParkingSpace space("A01");

    auto dashboard = make_shared<DashboardObserver>();
    auto notification = make_shared<NotificationObserver>();

    space.registerObserver(dashboard);
    space.registerObserver(notification);

    // Test 1: Reservation
    space.setStatus("Reserved");

    assert(dashboard->getSpaceStatus("A01") == "Reserved");
    assert(notification->getNotifications().size() == 1);

    cout << "Reservation Test Passed!" << endl;

    // Test 2: Check-in
    space.setStatus("Occupied");

    assert(dashboard->getSpaceStatus("A01") == "Occupied");
    assert(notification->getNotifications().size() == 2);

    cout << "Check-in Test Passed!" << endl;

    // Test 3: Check-out
    space.setStatus("Available");

    assert(dashboard->getSpaceStatus("A01") == "Available");
    assert(notification->getNotifications().size() == 3);

    cout << "Check-out Test Passed!" << endl;

    // Test 4: No Status Change
    space.setStatus("Available");

    assert(notification->getNotifications().size() == 3);

    cout << "Duplicate Notification Test Passed!" << endl;

    // Test 5: Remove Observer
    space.removeObserver(notification);

    space.setStatus("Reserved");

    assert(dashboard->getSpaceStatus("A01") == "Reserved");
    assert(notification->getNotifications().size() == 3);

    cout << "Remove Observer Test Passed!" << endl;

    // Display Notifications
    cout << "\nNotifications:" << endl;

    for (const auto& message : notification->getNotifications())
    {
        cout << message << endl;
    }

    cout << "\nAll Observer Tests Passed!" << endl;

    return 0;
}