from tempfile import TemporaryDirectory
from pathlib import Path
from datetime import date, timedelta
from Database import database, repository as db
from Integration.smartpark_service import SmartParkService, stamp

def run():
    day = date(2027,11,25)
    t = stamp(day,17)
    s = SmartParkService()
    s.now = lambda: t-3600
    s.register("Driver", "driver@test.com", "Driver123")
    s.login("driver@test.com", "Driver123")
    s.register_vehicle("ABC", "Car")
    db.add_parking_space("A1","Standard")
    s.load_data()
    a = ("A1","ABC","Hourly",day,None,17,18)
    rid = s.reserve_space(*a)
    assert not s.quote(*a[1:])[0]
    assert s.quote("ABC","Hourly",day,None,18,19)[0]==["A1"]
    assert s.get_all_spaces()[0]["status"]=="Available"
    s.now = lambda: t
    s.check_in(rid)
    s.load_data()
    for delay, cost in [(0,0),(1,20),(60,20),(61,40)]:
        s.now = lambda: t+3600+delay*60
        assert s.checkout_preview(rid)[3]==cost
    s.check_out(rid)
    assert db.get_reservation(rid)["total_fee"]==60
    for plan,days,price in [("Daily",1,432),("Weekly",7,2688),("Monthly",30,10080)]:
        day += timedelta(days=1)
        rid = s.reserve_space("A1","ABC",plan,day,day+timedelta(days=days))
        assert db.get_reservation(rid)["total_fee"]==price
        t = stamp(day,15)+123
        s.now = lambda: t
        assert s.check_in(rid)==t+days*86400
        s.load_data()
        s.check_out(rid)
    day += timedelta(days=1)
    rid = s.reserve_space("A1","ABC","Daily",day,day+timedelta(days=1))
    tomorrow = day+timedelta(days=1)
    assert not s.quote("ABC","Hourly",tomorrow,None,18,19)[0]
    t = stamp(day,13)
    s.check_in(rid)
    assert s.quote("ABC","Hourly",tomorrow,None,18,19)[0]
    nxt = s.reserve_space("A1","ABC","Hourly",tomorrow,None,18,19)
    t = stamp(tomorrow,18)
    try:
        s.check_in(nxt)
    except ValueError:
        pass
    else:
        raise AssertionError("Concurrent occupancy")
    s.check_out(rid)
    s.check_in(nxt)
    s.check_out(nxt)
    print("Schedule tests passed")

if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        database.DB_PATH = Path(folder)/"test.db"
        run()
