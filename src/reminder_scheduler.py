"""Schedule the follow-up for a delivered signed legal document."""

from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import date, timedelta

from . import infrai


@dataclass(frozen=True)
class MatterIntake:
    matter_reference: str
    signed_document_delivered: date
    deadline: date


@dataclass(frozen=True)
class ReminderPlan:
    matter_reference: str
    remind_on: date


def plan_follow_up(matter: MatterIntake, lead_days: int = 7) -> ReminderPlan:
    """Choose a reminder seven days before the deadline, after delivery if needed."""
    preferred = matter.deadline - timedelta(days=lead_days)
    remind_on = max(preferred, matter.signed_document_delivered)
    return ReminderPlan(matter.matter_reference, remind_on)


def schedule_follow_up(matter: MatterIntake, task_url: str) -> tuple[ReminderPlan, str]:
    plan = plan_follow_up(matter)
    job = infrai.cron.create(
        cron_expr=f"0 9 {plan.remind_on.day} {plan.remind_on.month} *",
        task=task_url,
    )
    return plan, job["job_id"]


def main() -> None:
    matter = MatterIntake(
        matter_reference="MAT-1042",
        signed_document_delivered=date(2026, 10, 1),
        deadline=date(2026, 10, 15),
    )
    plan, job_id = schedule_follow_up(
        matter, os.environ.get("REMINDER_TASK_URL", "https://example.com/legal/reminders/deadline")
    )
    print(f"{plan.matter_reference}: reminder on {plan.remind_on.isoformat()} (job {job_id})")


if __name__ == "__main__":
    main()
