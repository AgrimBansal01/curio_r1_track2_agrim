# Curio Recruitment — Round 1, Track 02
## Decision Architecture

### Overview
This project implements a decision-making agent for a household navigation task. It selects the next action using the mission instructions, current observations, prior experiences, and current-run memory.

The implementation uses a **rule-based decision system**.

### Features
- Parses mission instructions and constraints.
- Selects actions based on available observations.
- Uses prior experiences to guide exploration.
- Remembers failed movements during the current run.
- Avoids restricted areas.
- Handles ambiguous targets and uncertain observations.
- Validates decisions before returning them.
- Stops and reports when safe or valid progress is not possible.

### Project Structure
```text
track2_decision/
├── starter/
│   ├── decision.py
│   └── run_demos.py
├── tests/
│   └── evaluate.py
├── outputs/
├── prior_experiences.json
├── scenarios.json
├── README.md
├── writeup.md
├── DEVLOG.md
├── DECISIONS.md
├── SETUP.md
└── AI_USE.md
```

### Requirements
- Python 3.x
- No external Python packages required for the core implementation.

### Running the Demos
From the project root:

```powershell
python starter/run_demos.py
```

### Running Custom Tests
```powershell
python tests/evaluate.py
```

### Current Test Results
- Supplied demos: 11 executed.
- Custom evaluation tests: 5/5 passed.
- Custom test accuracy: 100%.

The custom evaluation suite is small and manually designed; these results should not be interpreted as proof of correctness in every possible scenario.

### Implementation Notes
The agent uses deterministic rules rather than an integrated LLM. Its decisions are validated against the expected action format and safety constraints.

