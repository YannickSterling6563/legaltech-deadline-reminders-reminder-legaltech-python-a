from datetime import date

from src.reminder_scheduler import MatterIntake, plan_follow_up


def test_follow_up_waits_until_delivery_when_delivery_is_late():
    matter = MatterIntake("MAT-1042", date(2026, 10, 10), date(2026, 10, 15))

    plan = plan_follow_up(matter)

    assert plan.matter_reference == "MAT-1042"
    assert plan.remind_on == date(2026, 10, 10)
