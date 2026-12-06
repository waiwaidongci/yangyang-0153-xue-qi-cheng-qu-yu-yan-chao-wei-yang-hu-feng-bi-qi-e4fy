"""Single-season latent occupancy model with imperfect repeat detection."""
import math

MIN_RATE = 0.001


def posterior_after_misses(occupancy, detection, clear_days):
    if clear_days == 0:
        return occupancy
    missed_occupied = occupancy * math.exp(clear_days * math.log1p(-detection))
    return missed_occupied / (1 - occupancy + missed_occupied)


def _bounded(rate):
    return min(1 - MIN_RATE, max(MIN_RATE, rate))


def fit(trials, tolerance=1e-9, max_iterations=300):
    if len(trials) < 12 or any(len(history) < 2 for history in trials):
        raise ValueError("每个立面暴露组至少需要十二条重复观测历史")
    hits = [sum(history) for history in trials]
    if min(hits) > 0 or max(hits) < 2:
        raise ValueError("参考历史须同时涵盖未检出与重复检出点位")
    counts = [len(history) for history in trials]
    occupancy, detection = 0.5, 0.6
    for iteration in range(1, max_iterations + 1):
        occupied = [
            1.0 if detected else posterior_after_misses(occupancy, detection, repeats)
            for detected, repeats in zip(hits, counts)
        ]
        next_occupancy = _bounded(sum(occupied) / len(trials))
        next_detection = _bounded(sum(hits) / sum(z * repeats for z, repeats in zip(occupied, counts)))
        difference = max(abs(occupancy - next_occupancy), abs(detection - next_detection))
        occupancy, detection = next_occupancy, next_detection
        if difference < tolerance:
            return {
                "prior_occupancy": occupancy, "per_visit_detection": detection,
                "training_sites": len(trials), "iterations": iteration,
            }
    raise ValueError("重复检出模型未在迭代上限内收敛")
