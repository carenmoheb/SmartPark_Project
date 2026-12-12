from contextlib import closing
from datetime import datetime, timedelta, time
from zoneinfo import ZoneInfo
from time import time as clock
from Database.database import get_connection
from Integration import smartpark_core as core
from Database import repository as db
from Database import authentication as auth
from Database.database import initialize_database

CAIRO = ZoneInfo("Africa/Cairo")
DAYS = {"Daily": 1, "Weekly": 7, "Monthly": 30}


def stamp(day, hour=0):
    local = datetime.combine(day, time(hour), CAIRO)
    value = int(local.timestamp())
    if hour and datetime.fromtimestamp(value, CAIRO).hour != hour:
        raise ValueError("This hour does not exist in Cairo")
    return value


def display(value):
    return datetime.fromtimestamp(value, CAIRO).strftime("%d/%m/%Y %I:%M:%S %p") if value else "-"


def history(rows):
    for row in rows:
        start = row["starts"]
        hourly = row["pricing_type"] == "Hourly"
        row["from_date"] = display(start) if hourly else display(start)[:10]
        row["to_date"] = display(row["due"]) if hourly else (
            (datetime.fromtimestamp(start, CAIRO).date() + timedelta(hours=row["duration"])).strftime("%d/%m/%Y")
            if start else "-")
        row["deadline"] = display(row["due"]) if hourly or row["checked_in"] else "At check-in" if start else "-"
        row["arrival"] = display(row["checked_in"])
        row["departure"] = display(row["checked_out"])
        row["hours"] = row["duration"]
    return rows


class SmartParkService:
    def now(self):
        return int(clock())

    def refresh(self):
        now = self.now()
        missed = db.fetch_all("""
            SELECT reservation_id, user_id FROM Reservations
            WHERE status = 'Reserved'
              AND (
                  (arrival_limit IS NOT NULL AND arrival_limit <= ?)
                  OR (arrival_limit IS NULL AND due IS NOT NULL AND due <= ?)
                  OR (starts IS NULL AND arrival_limit IS NULL AND due IS NULL)
              )
        """, (now, now))
        for r in missed:
            if self.reservation_service.get_reservation(r["reservation_id"]).get_status() == "Reserved":
                self.reservation_service.cancel_reservation(r["reservation_id"], r["user_id"], now)
        self.reservation_service.refresh(now)
        current_db = {s["space_id"]: s["status"] for s in db.get_all_parking_spaces()}
        needs_sync = bool(missed) or any(
            current_db.get(sid) != self.parking_service.get_space(sid)["status"]
            for sid in self.parking_service.get_all_spaces()
        )
        if needs_sync:
            with closing(get_connection()) as con, con:
                if missed:
                    con.executemany("UPDATE Reservations SET status='Cancelled' WHERE reservation_id=?",
                                    [(r["reservation_id"],) for r in missed])
                self.sync(con)

    def sync(self, con):
        con.executemany("UPDATE ParkingSpaces SET status=? WHERE space_id=?",
                        [(self.parking_service.get_space(i)["status"], i)
                         for i in self.parking_service.get_all_spaces()])


    def __init__(self):
        initialize_database()
        self.current_user = None
        self.load_data()

    # ==========================
    # DATABASE SYNCHRONIZATION
    # ==========================

    def load_data(self):
        self.vehicle_service = core.VehicleRegistrationService()
        self.parking_service = core.ParkingManagementService()

        self.reservation_service = core.ReservationService(
            self.vehicle_service,
            self.parking_service
        )

        # Restore vehicles
        for vehicle in db.get_all_vehicles():
            self.vehicle_service.register_vehicle(
                vehicle["user_id"],
                vehicle["plate_number"],
                vehicle["vehicle_type"]
            )

        # Restore parking spaces
        for space in db.get_all_parking_spaces():
            self.parking_service.add_space(
                space["space_id"],
                space["space_type"]
            )

        # Restore reservations
        for reservation in db.get_all_reservations():
            self.reservation_service.restore_reservation(
                reservation["reservation_id"],
                reservation["user_id"],
                reservation["plate_number"],
                reservation["space_id"],
                reservation["pricing_type"],
                reservation["duration"],
                reservation["total_fee"],
                reservation["status"],
                reservation["checked_in"] or reservation["starts"] or 0,
                reservation["due"] or 0, self.now(), False
            )
        self.refresh()

    def save_operation(self, operation):
        try:
            return operation()
        except Exception:
            self.load_data()
            raise

    # ==========================
    # AUTHENTICATION
    # ==========================

    def register(self, name, email, password):
        return auth.register(name, email, password)

    def login(self, email, password):
        self.current_user = None
        self.current_user = auth.login(email, password)
        return self.current_user

    def logout(self):
        self.current_user = None

    def require_login(self):
        if self.current_user is None:
            raise ValueError("Please login first")

        return self.current_user["user_id"]

    def require_admin(self):
        user_id = self.require_login()

        if not auth.is_admin(user_id):
            raise ValueError("Admin access required")

    # ==========================
    # VEHICLE MANAGEMENT
    # ==========================

    def register_vehicle(self, plate_number, vehicle_type):
        user_id = self.require_login()
        plate_number = plate_number.strip().upper()

        def operation():
            self.vehicle_service.register_vehicle(
                user_id, plate_number, vehicle_type
            )

            db.add_vehicle(
                user_id, plate_number, vehicle_type
            )

        return self.save_operation(operation)

    def remove_vehicle(self, plate):
        uid = self.require_login()
        self.refresh()
        db.remove_vehicle(uid, plate)
        self.load_data()

    def get_my_vehicles(self):
        user_id = self.require_login()
        return db.get_user_vehicles(user_id)

    def get_all_vehicles(self):
        self.require_admin()
        return db.get_all_vehicles()

    # ==========================
    # PARKING MANAGEMENT
    # ==========================

    def add_space(self, space_id, space_type):
        self.require_admin()
        space_id = space_id.strip().upper()

        def operation():
            self.parking_service.add_space(
                space_id, space_type
            )

            db.add_parking_space(
                space_id, space_type
            )

        return self.save_operation(operation)

    def remove_space(self, space_id):
        self.require_admin()

        def operation():
            self.refresh()
            if db.fetch_one("SELECT 1 FROM Reservations WHERE space_id=? AND status IN ('Reserved','Active')", (space_id,)):
                raise ValueError("This space still has a booking")
            self.parking_service.remove_space(space_id)
            db.remove_parking_space(space_id)

        return self.save_operation(operation)

    def get_all_spaces(self):
        self.require_login()

        self.refresh()
        return [
            self.parking_service.get_space(space_id)
            for space_id in self.parking_service.get_all_spaces()
        ]

    def parking_schedule(self):
        """Only expose space IDs, booking states and time ranges to drivers."""
        self.require_login()
        self.refresh()
        now = self.now()
        schedule = {}
        rows = db.fetch_all("""SELECT space_id,status,starts,checked_in,due,pricing_type,duration
            FROM Reservations WHERE status IN ('Reserved','Active')
            ORDER BY status='Active' DESC, starts IS NULL, starts""")
        for row in rows:
            active = row["status"] == "Active"
            start = row["checked_in"] or row["starts"]
            end = row["due"]
            state = "Occupied" if active else "Reserved"
            if not start:
                detail = "Time unavailable"
            elif not active and row["pricing_type"] != "Hourly":
                day = datetime.fromtimestamp(start, CAIRO).date()
                until = day + timedelta(hours=row["duration"])
                detail = f"From {day:%d/%m/%Y}\nTo {until:%d/%m/%Y}\nTime set at check-in"
            elif not end:
                fmt = "%d/%m/%y  %I:%M %p" if not active else "%d/%m/%y  %I:%M:%S %p"
                a = datetime.fromtimestamp(start, CAIRO).strftime(fmt)
                detail = f"Checked in {a}\nNo scheduled deadline" if active else f"From {a}\nEnd time unavailable"
            else:
                fmt = "%d/%m/%y  %I:%M %p" if not active else "%d/%m/%y  %I:%M:%S %p"
                a = datetime.fromtimestamp(start, CAIRO).strftime(fmt)
                b = datetime.fromtimestamp(end, CAIRO).strftime(fmt)
                detail = f"From {a}\nTo {b}"
                if active and now > end:
                    detail += "\nOverdue • Still occupied"
            schedule.setdefault(row["space_id"], []).append((state, detail, bool(start and start>now)))
        return schedule

    def calculate_fee(self, pricing_type, duration):
        self.require_login()
        return self.reservation_service.calculate_fee(pricing_type, float(duration))

    def quote(self, plate, plan, day, end_day=None, first=0, last=0):
        uid = self.require_login()
        if not self.vehicle_service.is_owner(uid, plate):
            raise ValueError("Select your own vehicle")
        self.refresh()
        now = self.now()
        if day < datetime.fromtimestamp(now, CAIRO).date():
            raise ValueError("Choose today or a future date")
        if plan == "Hourly":
            if not 0 <= first < last <= 24:
                raise ValueError("End time must follow start time")
            start = stamp(day, first)
            limit = end = stamp(day + timedelta(days=last//24), last%24)
            if start < now or datetime.fromtimestamp(start, CAIRO).hour != first:
                raise ValueError("Choose a valid future start time")
            hours = (end-start)//3600
        else:
            days = (end_day-day).days
            if days <= 0 or days % DAYS[plan]:
                raise ValueError(f"Select a multiple of {DAYS[plan]} day(s)")
            hours = days * 24
            start = stamp(day)
            limit = stamp(day + timedelta(days=1))
            end = limit + hours*3600
        kind = self.vehicle_service.get_vehicle(plate).get_parking_space_type()
        spaces = [i for i in self.parking_service.get_all_spaces()
                  if self.parking_service.get_space(i)["space_type"] == kind and
                  self.reservation_service.available(plate, i, start, end, now, 0)]
        return spaces, self.calculate_fee(plan, hours), hours, start, limit, end

    def reserve_space(self, space, plate, plan, *dates):
        uid = self.require_login()
        spaces, fee, hours, start, limit, end = self.quote(plate, plan, *dates)
        if space not in spaces:
            raise ValueError("No matching space available for this period")

        def save():
            rid = self.reservation_service.reserve_space(uid, plate, space, plan, hours,
                                                          start, end, self.now())
            with closing(get_connection()) as con, con:
                con.execute("""INSERT INTO Reservations
                    (reservation_id,user_id,plate_number,space_id,pricing_type,duration,
                     total_fee,starts,arrival_limit,due) VALUES(?,?,?,?,?,?,?,?,?,?)""",
                    (rid,uid,plate,space,plan,hours,fee,start,limit,end))
                self.sync(con)
            return rid
        return self.save_operation(save)

    def owned(self, rid):
        uid = self.require_login()
        self.refresh()
        row = db.get_reservation(rid)
        if not row or row["user_id"] != uid:
            raise ValueError("Select your own reservation")
        return row

    def checkout_preview(self, rid):
        row = self.owned(rid)
        if row["status"] != "Active":
            raise ValueError("Check in before checking out")
        now = self.now()
        extra = self.reservation_service.extra_fee(row["due"] or 0, now)
        return row["total_fee"], row["due"], now, extra

    def transition(self, rid, status, approved=None):
        row = self.owned(rid)
        uid, now = row["user_id"], self.now()
        due = row["due"]
        core = self.reservation_service

        def save():
            deadline, arrival, departure, extra = due, row["checked_in"], None, 0
            if status == "Active":
                if row["starts"] and row["arrival_limit"] and not row["starts"] <= now < row["arrival_limit"]:
                    raise ValueError("Check in during the booked hour range or on the selected start date")
                if not deadline or row["pricing_type"] != "Hourly":
                    deadline = now + round(row["duration"]*3600)
                arrival = now
                core.check_in(rid, uid, now, deadline)
            elif status == "Completed":
                departure = now
                extra = core.extra_fee(due or 0, now)
                if approved is not None and approved != extra:
                    raise ValueError("The extra fee changed. Review checkout again.")
                core.check_out(rid, uid, now)
            else:
                core.cancel_reservation(rid, uid, now)
            with closing(get_connection()) as con, con:
                con.execute("""UPDATE Reservations SET status=?,due=?,checked_in=?,checked_out=?,
                            extra_fee=?,total_fee=total_fee+? WHERE reservation_id=?""",
                            (status,deadline,arrival,departure,extra,extra,rid))
                self.sync(con)
            return deadline
        return self.save_operation(save)

    def check_in(self, rid):
        return self.transition(rid, "Active")

    def check_out(self, rid, approved=None):
        return self.transition(rid, "Completed", approved)

    def cancel_reservation(self, rid):
        self.transition(rid, "Cancelled")

    def get_my_reservations(self):
        uid = self.require_login()
        self.refresh()
        return history(db.get_user_reservations(uid))

    def get_all_reservations(self):
        self.require_admin()
        self.refresh()
        return history(db.get_all_reservations())

    def get_dashboard(self):
        self.require_admin()
        self.refresh()
        space_ids = self.parking_service.get_all_spaces()
        statuses = [
            self.parking_service.get_dashboard_status(space_id)
            for space_id in space_ids
        ]

        return {
            "total": len(statuses),

            "available": sum(
                status == "Available" for status in statuses
            ),

            "reserved": sum(
                status == "Reserved" for status in statuses
            ),

            "occupied": sum(
                status == "Occupied" for status in statuses
            )
        }

    def get_notifications(self):
        self.require_admin()
        self.refresh()
        return self.parking_service.get_notifications()