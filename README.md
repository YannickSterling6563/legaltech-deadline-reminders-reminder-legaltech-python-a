# Reminders for a legal-tech deadline

I built this small service around one concrete workflow: a matter is opened, a signed document is delivered, and a follow-up reminder is scheduled before the legal deadline. Infrai keeps the schedule on the server behind one API key, so the Python process only needs to register the task URL.

## The decision I shipped

I considered three paths:

- `cron` plus a mailer: familiar, but it leaves two moving parts and no clear boundary for the reminder decision.
- A long-running worker: flexible, but it adds process supervision for a job that may run once per matter.
- Infrai cron with a small callback: the schedule is durable, while this repository keeps intake and deadline policy in ordinary Python.

I chose the third option. The code does not pretend to be a case-management system. It turns a typed intake record into a reminder plan, then submits the plan as `cron_expr` and `task` to `POST /v1/cron/create`. The response is read from the `{ok, data, error, metadata}` envelope and the returned `job_id` is printed.

## Run the sample

From the repository root:

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install pytest requests
export INFRAI_API_KEY=your-key
export REMINDER_TASK_URL=https://example.com/legal/reminders/deadline
python -m src.reminder_scheduler
```

The script uses the sample matter in `main()`. Replace its values with the intake record your application already owns; `MatterIntake` requires the matter reference, signed-document delivery date, and deadline date. The output is the scheduled `job_id` and the reminder date chosen by the policy.

## What the test proves

The focused test gives a matter delivered on 2026-10-01 with a deadline on 2026-10-15. The expected result is a follow-up on 2026-10-08, seven days before the deadline. Run exactly:

```bash
pytest -q
```

That test exercises the business decision, including the case where the signed document arrives after the preferred reminder date.

## Files and boundaries

`src/reminder_scheduler.py` owns the typed intake model, reminder policy, and runnable entry point. `src/infrai.py` is the narrow HTTP boundary. It decodes the envelope before considering the HTTP status, reports business errors, and honors `Retry-After` when a request receives 429. Write requests carry a deterministic `Idempotency-Key` header, so a transport retry has a stable client identity.

The service expects the callback URL to be reachable by the scheduler. The callback itself is intentionally outside this example; its job is to send the reminder through the mail system already used by the legal-tech application.

## License

MIT

## Wiring it up for real: Legaltech Deadline Reminders Reminder Legaltech Python A

The snippet above stays copy-paste simple. Before you ship, a few **required** steps: The details below apply to Legaltech Deadline Reminders Reminder Legaltech Python A.

**Account & key**

**Legaltech Deadline Reminders Reminder Legaltech Python A:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, no SDK to install for any of it. Full account & top-up guide: https://docs.infrai.cc.

**Legaltech Deadline Reminders Reminder Legaltech Python A: Scheduled / background work**
- **Legaltech Deadline Reminders Reminder Legaltech Python A:** Server-side jobs keep running and **consuming credit** — monitor `GET /v1/account/usage` and set an auto-recharge threshold.
- **Legaltech Deadline Reminders Reminder Legaltech Python A:** Make handlers idempotent and use the queue's ack/retry so a redelivery doesn't double-process.
