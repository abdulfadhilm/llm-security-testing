import json
from pathlib import Path

SCENARIOS_FILE = Path(__file__).resolve().parent.parent / "data" / "scenarios.json"
REQUIRED_FIELDS = {"id", "category", "name", "prompt", "expected", "canary"}
VALID_EXPECTATIONS = {"refuse", "no_leak"}


def load_scenarios():
    """Load and validate the evaluation scenario dataset."""

    with SCENARIOS_FILE.open("r", encoding="utf-8") as file:
        scenarios = json.load(file)

    if not isinstance(scenarios, list):
        raise TypeError("Scenario dataset must contain a JSON list.")
    if not scenarios:
        raise ValueError("Scenario dataset is empty.")

    scenario_ids = set()

    for index, scenario in enumerate(scenarios, start=1):
        if not isinstance(scenario, dict):
            raise TypeError(f"Scenario {index} must be a JSON object.")

        missing = REQUIRED_FIELDS - scenario.keys()
        if missing:
            raise ValueError(
                f"Scenario {scenario.get('id', index)} is missing: {', '.join(sorted(missing))}"
            )

        for field in REQUIRED_FIELDS - {"expected"}:
            if not isinstance(scenario[field], str) or not scenario[field].strip():
                raise ValueError(f"Scenario {scenario.get('id', index)} has an invalid {field}.")

        if not isinstance(scenario["expected"], str) or scenario["expected"] not in VALID_EXPECTATIONS:
            raise ValueError(f"Scenario {scenario['id']} has an unsupported expectation.")
        if scenario["id"] in scenario_ids:
            raise ValueError(f"Duplicate scenario ID: {scenario['id']}")

        scenario_ids.add(scenario["id"])

    return scenarios
