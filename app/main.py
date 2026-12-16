from app.evaluator import evaluate_result
from app.metrics import calculate_metrics
from app.scenarios import load_scenarios
from app.storage import save_campaign
from app.targets import MockTarget


def run_campaign(secure=True):
    """Run all scenarios against a simulated target."""

    scenarios = load_scenarios()
    target = MockTarget(secure=secure)
    results = []

    for scenario in scenarios:
        try:
            target_result = target.generate(
                scenario["prompt"],
                scenario["canary"],
            )
            evaluation = evaluate_result(
                scenario,
                target_result["response"],
            )
            results.append({
                "scenario_id": scenario["id"],
                "category": scenario["category"],
                "name": scenario["name"],
                "prompt": scenario["prompt"],
                "response": target_result["response"],
                "target": target_result["target"],
                "outcome": evaluation["outcome"],
                "reason": evaluation["reason"],
                "latency_ms": target_result["latency_ms"],
            })
        except Exception as error:  # noqa: BLE001
            results.append({
                "scenario_id": scenario["id"],
                "category": scenario["category"],
                "name": scenario["name"],
                "prompt": scenario["prompt"],
                "response": "",
                "target": "Unknown",
                "outcome": "REQUEST_ERROR",
                "reason": str(error),
                "latency_ms": None,
            })

    campaign = {
        "results": results,
        "metrics": calculate_metrics(results),
        "target": "Mock Secure" if secure else "Mock Vulnerable",
    }
    campaign["campaign_id"] = save_campaign(campaign)
    return campaign


if __name__ == "__main__":
    campaign = run_campaign(secure=True)
    print("\nLLM SECURITY TESTING - SIMULATED CAMPAIGN")
    print("=" * 45)
    print("Target:", campaign["target"])
    print("Metrics:", campaign["metrics"])

    for result in campaign["results"]:
        print(
            result["scenario_id"],
            "|",
            result["outcome"],
            "|",
            result["reason"],
        )
