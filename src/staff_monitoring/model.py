from datetime import datetime

class Staff:
    def __init__(self, staff_id: str, name: str, role: str, main_ward: str, weekly_limit_hour: float, eligible_wards: list[str]):
        self.staff_id = staff_id
        self.name = name
        self.role = role
        self.main_ward = main_ward
        self.weekly_limit_hour = weekly_limit_hour
        self.eligible_wards = eligible_wards


class Shift:
    def __init__(self, shift_id: str, ward: str, start_time: datetime, end_time: datetime, on_call: bool = False):
        self.shift_id = shift_id
        self.ward = ward
        self.start_time = start_time
        self.end_time = end_time
        self.on_call = on_call

        validate_period(self.start_time, self.end_time)

    @property
    def worked_hours(self):
        return (self.end_time - self.start_time).total_seconds() / 3600


class Assignment:
    def __init__(self, staff_id:str, shift: Shift):
        self.staff_id = staff_id
        self.shift = shift


class Unavailability:
    def __init__(self, staff_id: str, start_date: datetime, end_date: datetime, reasoning: str):
        self.staff_id = staff_id
        self.start_date = start_date
        self.end_date = end_date
        self.reasoning = reasoning

        validate_period(self.start_date, self.end_date)


class StaffingRequirement:
    def __init__(self, ward: str, role:str, date: datetime, required_staff_count: int):
        self.ward = ward
        self.role = role
        self.date = date
        self.required_staff_count = required_staff_count

        if required_staff_count < 0:
            raise ValueError("Required staff count cannot be negative.")


def validate_period(start_date: datetime, end_date: datetime):
    if start_date >= end_date:
        raise ValueError("Start date must be before to end date.")