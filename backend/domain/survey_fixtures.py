"""Generate labeled-as-synthetic repeat surveys with imperfect detectability and empty sites."""
from random import Random


def historic_trials():
    rng = Random(1536)
    for exposure, occupancy, detection in (("open", 0.36, 0.71), ("sheltered", 0.59, 0.58)):
        for site_no in range(1, 51):
            occupied = rng.random() < occupancy
            for repeat in range(1, 5):
                # Draw each visit whether or not its site was occupied.
                sighting = rng.random() < detection
                yield exposure, f"SIM-{site_no:02d}", repeat, occupied and sighting


def initial_visits():
    for code in ("COURT", "NORTH", "SOUTH"):
        for index, (day, observer) in enumerate(((9, "TEAM-A"), (11, "TEAM-B"), (14, "TEAM-A")), 1):
            observation = "detected" if code == "NORTH" and day == 14 else "clear"
            yield code, f"2026-06-{day:02d}", observation, 18, observer, f"MOCK-{code}-{index}"
    yield "COURT", "2026-06-13", "obscured", 8, "TEAM-C", "MOCK-COURT-FOG"
