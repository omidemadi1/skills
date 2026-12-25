"""Capacity-aware scheduling: spread open tasks over future days without overloading any day."""
from __future__ import annotations

import datetime as dt


def schedule(items, start: dt.date, capacity_for, effort_for, horizon_days: int = 21):
    """Place tasks on days, most important first.

    items: list of (task_id, due_date or None), already ranked by importance.
    capacity_for(day) -> effort units available that day.
    effort_for(task_id) -> effort units the task needs.

    A task goes on the earliest day with room. A task with a future due date stays on or
    before that date when it can. If it cannot, it goes on the earliest later day and is
    marked late. A task already past due is placed as early as possible.
    A task bigger than one day's capacity is placed alone on a day.

    Returns (placed, late, unplaced): placed maps id -> date, late is a set of ids,
    unplaced is a list of ids that do not fit in the horizon.
    """
    horizon_end = start + dt.timedelta(days=horizon_days - 1)
    used: dict = {}
    placed: dict = {}
    late: set = set()
    unplaced: list = []

    def fits(day: dt.date, effort: float) -> bool:
        return used.get(day, 0) + effort <= capacity_for(day) or used.get(day, 0) == 0

    def first_fit(effort: float, last: dt.date):
        day = start
        while day <= last:
            if fits(day, effort):
                return day
            day += dt.timedelta(days=1)
        return None

    for task_id, due in items:
        effort = effort_for(task_id)
        overdue = due is not None and due < start
        deadline = horizon_end if (due is None or overdue) else min(due, horizon_end)
        day = first_fit(effort, deadline)
        is_late = False
        if day is None and deadline < horizon_end:
            day = first_fit(effort, horizon_end)
            is_late = day is not None
        if day is None:
            unplaced.append(task_id)
            continue
        used[day] = used.get(day, 0) + effort
        placed[task_id] = day
        if is_late:
            late.add(task_id)
    return placed, late, unplaced
