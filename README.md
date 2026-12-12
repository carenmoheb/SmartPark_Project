# SmartPark personal edition
This private copy contains your original accounts, saved email list and parking records. Do not publish it or share it with others.
Extract into a fresh folder. Run Setup_and_Run.bat once using Windows Python 3.14 x64 and MSVC C++ build tools. The scheduled database migration creates a local backup. For later launches use Open_SmartPark.bat. Password autofill depends on Windows Credential Manager.

## Booking rules

- Cairo local time. Choose a future whole hour and an end time on the same date, including midnight at the end. A late arrival does not move the hourly deadline.
- Dates specify the number of full units. Daily costs 432 EGP per 24 hours, Weekly 2,688 per 168 hours and Monthly 10,080 per 720 hours. Choose multiples of 1, 7 or 30 days. The end date is exclusive. The exact countdown starts at check-in on the first date.
- Before check-in, the spot and vehicle are held through the latest possible departure (end of arrival day plus booked duration). Checking in releases unused time. Missed reservations are cancelled on refresh. Active overstays block check-in until checkout.
- The booked price is retained for early departure. Each started extra hour costs 20 EGP, including partial minutes. Confirmation calculates again if the price changes. No payment is processed.
- Old bookings retain original prices. Database initialization automatically backs up the database before schema migration or legacy cleanup, resolves obsolete undated legacy bookings (`Active` -> `Completed`, `Reserved` -> `Cancelled`), and preserves all valid scheduled reservations. Active checked-in vehicles stay `Occupied` until checkout even after their deadline so extra fees can apply.
- Use one app instance per database. Dashboard stats and parking cards refresh every 15 seconds. Run tests with `py -m Tests.DatabaseTest`, `py -m Tests.DriverTest`, `py -m Tests.ScheduleTest`, and `py -m Tests.MigrationAndSyncTest`.


Edit Frontend/support_phone.txt to set the help number.
