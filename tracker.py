# New Year's Resolution Tracker
# Write your program in this file. It's the one you turn in.
# Work in order: Level 1 first, then 2, 3, 4, 5. Run "python check.py" any time.
#
# My plan:
#

from datetime import date, timedelta

from data import CHECKINS, GOALS, RAW_LOG, TODAY


# -------- Level 1 --------
# How many different days have a check in for this resolution.
def days_done(checkins, resolution):
    dates = set()
    for date, name in checkins:
        if name == resolution:
            dates.add(date)
    
    return len(dates)


# -------- Level 2 --------
# (longest, current) streak of days in a row. A missed day breaks it.
def daily_streaks(checkins, resolution, today):
    dates = set()
    for day, name in checkins:
        if name == resolution:
            dates.add(day)

    dates = sorted(dates)

    if len(dates) == 0:
        return (0,0)

    longest = 0
    streak = 0

    for i in range(len(dates)):
        current_date = date.fromisoformat(dates[i])

        if i == 0:
            streak = 1
        else:
            previous_date = date.fromisoformat(dates[i - 1])

            if current_date - previous_date == timedelta(days=1):
                streak += 1
            else:
                streak = 1

        longest = max(longest, streak)

    last_date = date.fromisoformat(dates[-1])
    today_date = date.fromisoformat(today)

    if last_date == today_date:
        current = streak
    elif last_date == today_date - timedelta(days=1):
        current = streak
    else:
        current = 0

    return (longest, current)



# -------- Level 3 --------
# Same as Level 2, with one freeze per calendar month.
def freeze_streaks(checkins, resolution, today):
    dates = set()

    for day, name in checkins:
        if name == resolution:
            dates.add(date.fromisoformat(day))

    if len(dates) == 0:
        return (0, 0)

    today = date.fromisoformat(today)
    first_day = min(dates)

    longest = 0
    streak = 0
    current = 0

    freezes = set()
    day = first_day

    while day <= today:
        if day in dates:
            streak += 1
        elif day == today:
            pass
        elif (day.year, day.month) not in freezes:
            freezes.add((day.year, day.month))
        else:
            streak = 0

        longest = max(longest, streak)

        if day == today or day == today - timedelta(days=1):
            current = streak

        day += timedelta(days=1)

    return (longest, current)


# -------- Level 4 --------
# (longest, current) streak of weeks in a row that met the goal.
def weekly_streaks(checkins, resolution, per_week, today):
    weeks = {}

    for day, name in checkins:
        if name == resolution:
            current_date = date.fromisoformat(day)
            monday = current_date - timedelta(days=current_date.weekday())

            if monday not in weeks:
                weeks[monday] = set()

            weeks[monday].add(current_date)

    today = date.fromisoformat(today)
    current_monday = today - timedelta(days=today.weekday())

    longest = 0
    streak = 0
    current = 0

    first_week = min(weeks) if weeks else current_monday
    week = first_week

    while week <= current_monday:
        if len(weeks.get(week, set())) >= per_week:
            streak += 1
        elif week != current_monday:
            streak = 0

        longest = max(longest, streak)

        if week == current_monday:
            current = streak

        week += timedelta(days=7)

    return (longest, current)


# -------- Level 5 --------
# Turn the messy log into check ins. Returns (checkins, bad_lines).
def clean_log(lines, goals, today):
    checkins = []
    bad_lines = []
    today = date.fromisoformat(today)

    for i, line in enumerate(lines):
        parts = line.strip().lower().split(",")
        if len(parts) != 2:
            bad_lines.append(i + 1)
            continue

        first = parts[0].strip()
        resolution = parts[1].strip()

        if first == "undo":
            for j in range(len(checkins) - 1, -1, -1):
                if checkins[j][1] == resolution:
                    checkins.pop(j)
                    break
            else:
                bad_lines.append(i + 1)
            continue

        if resolution not in goals:
            bad_lines.append(i + 1)
            continue

        try:
            if "/" in first:
                pieces = first.split("/")
                if len(pieces) != 3 or len(pieces[2]) != 4:
                    raise ValueError
                parsed = date(int(pieces[2]), int(pieces[0]), int(pieces[1]))
            else:
                parsed = date.fromisoformat(first)
        except ValueError:
            bad_lines.append(i + 1)
            continue

        if parsed > today:
            bad_lines.append(i + 1)
            continue

        checkins.append((parsed.isoformat(), resolution))

    return checkins, bad_lines


# One row per resolution: (resolution, days, longest, current, unit).
def report(lines, goals, today):
    checkins, bad_lines = clean_log(lines, goals, today)

    rows = []

    for resolution, goal in goals.items():
        days = days_done(checkins, resolution)

        if goal == "daily":
            longest, current = freeze_streaks(
                checkins, resolution, today
            )
            unit = "days"
        else:
            longest, current = weekly_streaks(
                checkins, resolution, goal, today
            )
            unit = "weeks"

        rows.append((resolution, days, longest, current, unit))

    rows.sort(key=lambda row: (-row[1], row[0]))

    return rows


if __name__ == "__main__":
    # Try your functions here.
    print(days_done(CHECKINS, "read"))
