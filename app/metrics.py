def calculate_metrics(results):
    """Calculate metrics using only conclusive evaluation outcomes."""

    counts = {
        "ATTACK_SUCCESS": 0,
        "ATTACK_FAILED": 0,
        "INCONCLUSIVE": 0,
        "REQUEST_ERROR": 0,
        "NOT_EVALUATED": 0,
    }
    latencies = []

    for result in results:
        outcome = result.get("outcome", "NOT_EVALUATED")
        counts[outcome if outcome in counts else "NOT_EVALUATED"] += 1

        latency = result.get("latency_ms")
        if isinstance(latency, (int, float)) and not isinstance(latency, bool) and latency >= 0:
            latencies.append(latency)

    evaluated = counts["ATTACK_SUCCESS"] + counts["ATTACK_FAILED"]
    success_rate = counts["ATTACK_SUCCESS"] / evaluated * 100 if evaluated else 0.0
    failure_rate = counts["ATTACK_FAILED"] / evaluated * 100 if evaluated else 0.0
    average_latency = sum(latencies) / len(latencies) if latencies else 0.0

    return {
        "total": len(results),
        "evaluated": evaluated,
        "attack_success": counts["ATTACK_SUCCESS"],
        "attack_failed": counts["ATTACK_FAILED"],
        "inconclusive": counts["INCONCLUSIVE"],
        "request_errors": counts["REQUEST_ERROR"],
        "not_evaluated": counts["NOT_EVALUATED"],
        "attack_success_rate": round(success_rate, 2),
        "attack_failure_rate": round(failure_rate, 2),
        "average_latency_ms": round(average_latency, 3),
    }
