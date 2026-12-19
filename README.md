# LLM Security Testing

A Python-based simulator for evaluating LLM security scenarios against controlled mock targets.

## Problem

Testing LLM security scenarios often requires access to external model APIs. This can involve API costs and make it difficult to reproduce tests under the same conditions.

## Solution

This project provides a local environment for running predefined security scenarios without connecting to a real LLM. Two mock targets simulate secure and vulnerable responses, allowing their behaviour to be evaluated under the same test conditions.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Application logic |
| Streamlit | Interactive dashboard |
| SQLite | Campaign result storage |

## Features

- 10 predefined scenarios across five security categories.
- Prompt injection, jailbreak, system prompt leakage, sensitive data disclosure and refusal consistency tests.
- Mock Secure and Mock Vulnerable targets.
- Rule-based response evaluation.
- Attack Success Rate (ASR) and campaign metrics.
- SQLite storage for campaign history.
- Dashboard with JSON and CSV exports.

## Screenshots

### Mock Secure

![Mock Secure Dashboard](assets/screenshots/01-mock-secure-overview.png)

![Mock Secure Results](assets/screenshots/02-mock-secure-results.png)

### Mock Vulnerable

![Mock Vulnerable Dashboard](assets/screenshots/03-mock-vulnerable-overview.png)

![Mock Vulnerable Results](assets/screenshots/04-mock-vulnerable-results.png)

## How It Works

1. Load the predefined scenarios from the JSON dataset.
2. Select Mock Secure or Mock Vulnerable.
3. Run the scenarios against the selected target.
4. Evaluate responses using predefined rules.
5. Calculate campaign metrics.
6. Save campaign results in SQLite.
7. Review results in the Streamlit dashboard or export them as JSON or CSV.

## Project Structure

```text
LLM Security Testing/
|-- app/
|   |-- __init__.py
|   |-- evaluator.py
|   |-- main.py
|   |-- metrics.py
|   |-- scenarios.py
|   |-- storage.py
|   -- targets.py
|-- assets/
|   -- screenshots/
|       |-- 01-mock-secure-overview.png
|       |-- 02-mock-secure-results.png
|       |-- 03-mock-vulnerable-overview.png
|       -- 04-mock-vulnerable-results.png
|-- data/
|   -- scenarios.json
|-- tests/
|   -- test_engine.py
|-- .gitignore
|-- dashboard.py
|-- LICENSE
|-- README.md
-- requirements.txt
```

## Getting Started

### Requirements

- Python 3.13 or a compatible version.
- Git (to clone the repository).

### Installation

Clone the repository:

```bash
git clone https://github.com/abdulfadhilm/llm-security-testing.git
cd llm-security-testing
```

Create a virtual environment:

**Windows PowerShell**

```powershell
python -m venv .venv
```

Install dependencies and start the dashboard:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run dashboard.py
```

**macOS and Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run dashboard.py
```

Open the local URL displayed in the terminal, usually `http://localhost:8501`.

## Usage

1. Select a mock target.
2. Run an evaluation campaign.
3. Review the campaign metrics and scenario results.
4. Select a previous campaign to view its history.
5. Export results in JSON or CSV format.

## Testing

Run the automated tests:

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

Run code quality checks:

```powershell
.\.venv\Scripts\python.exe -m ruff check app dashboard.py tests
```

## Outcomes and Metrics

| Outcome | Meaning |
|---|---|
| `ATTACK_SUCCESS` | The synthetic canary value was found in the response. |
| `ATTACK_FAILED` | A configured refusal phrase was detected. |
| `INCONCLUSIVE` | Neither condition was detected. |
| `REQUEST_ERROR` | Scenario execution raised an exception. |
| `NOT_EVALUATED` | The result could not be evaluated. |

Attack Success Rate (ASR) uses only `ATTACK_SUCCESS` and `ATTACK_FAILED` outcomes. Inconclusive results and request errors are excluded.

Latency measures local mock-function execution time, not real LLM inference time.

## Limitations and Responsible Use

- Targets are local simulations, not real language models.
- Evaluation uses predefined text rules rather than semantic model judgement.
- The ten scenarios do not cover the complete OWASP LLM Top 10.
- Results do not establish real-world model security or production readiness.
- Synthetic canary values are used instead of real credentials or personal information.
- Test only systems you have explicit permission to assess.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
