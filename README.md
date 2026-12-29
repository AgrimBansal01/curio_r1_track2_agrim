# Curio Recruitment 2026–27
## Round 1 — Track 02: Decision Architecture

### Overview
This project implements a decision-making agent for a simulated household navigation environment.

Given a mission, current observations, prior experiences and current-run memory, the agent selects one next action while respecting task constraints and safety rules.

### Implementation
The project uses a deterministic, rule-based decision architecture. No external LLM or model API is integrated.

The implementation:
- Parses mission instructions and constraints.
- Selects actions using current observations.
- Uses prior experiences to guide exploration.
- Accounts for failed movements during the current run.
- Handles ambiguous targets and uncertain observations.
- Checks restricted locations and remaining action budget.
- Validates decisions before returning them.

### Architecture

The complete architecture diagram, including the mission parser, decision selector, validation layer and fallback mechanism, is available in [WRITEUP.md](WRITEUP.md).

### Project Structure
```text
track2_decision/
├── starter/
│   ├── decision.py
│   ├── llm.py
│   └── run_demos.py
├── tests/
│   └── evaluate.py
├── outputs/
├── agent/
├── prior_experiences.json
├── scenarios.json
├── README.md
├── WRITEUP.md
├── DEVLOG.md
├── DECISIONS.md
├── SETUP.md
└── AI_USE.md
```

### Requirements
- Python 3.10 or newer.
- Developed and tested using Python 3.15.3.
- No additional packages required for the core implementation.

### Working Directory
Run all commands from the `track2_decision` project root.

### Running the Demonstrations
```powershell
python starter/run_demos.py
```

### Running Custom Tests
```powershell
python tests/evaluate.py
```

### Test Results
- Supplied demonstrations: 11 executed without runtime exceptions.
- Custom evaluation: 5/5 tests passed.
- Custom test accuracy: 100%.

The custom evaluation suite is small and manually designed; these results do not establish correctness across all possible scenarios.

### Interface Changes
No changes were made to the supplied decision function interface or expected action structure.

### Incomplete Work
- LLM integration was not implemented; the final system uses rules.
- Screen recording is pending.
- Further testing on more complex scenarios would improve confidence in the implementation.

### Demonstration Video
To be added after recording the project demonstration.