def load_start(schedule: dict) -> str:
    if "startAt" not in schedule:
        raise ValueError("MISSING_TIME")
    return schedule["startAt"]
