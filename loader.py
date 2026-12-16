def load_start(schedule: dict) -> str:
    if "startAt" in schedule:
        if "startsAt" in schedule and schedule["startsAt"] != schedule["startAt"]:
            raise ValueError("TIME_CONFLICT")
        return schedule["startAt"]

    if "startsAt" in schedule:
        return schedule["startsAt"]

    raise ValueError("MISSING_TIME")
