# Track 02 — Decision Architecture
## Project Writeup

### 1. Approach

The project implements a rule-based decision-making agent that chooses the next action in a household navigation environment.

The agent considers four main inputs:
- Mission instructions
- Current observations
- Prior experiences
- Current-run memory

The goal is to select an action that makes progress while respecting instructions, safety constraints, and the available action budget.

### 2. Architecture

The implementation follows this pipeline:

**Mission and observations → Mission parsing → Decision selection → Rule validation → Final action**

- **Mission parsing:** Extracts the target, required evidence, restrictions, and return requirements.
- **Decision selection:** Uses observations and experience to select an appropriate next action.
- **Rule validation:** Checks action format, movement restrictions, and repeated failures.
- **Final output:** Returns the selected action, reasoning, confidence, unknowns, and source.

### 3. Decision-Making Strategy

The agent uses the following principles:

1. Prefer direct action when the target and its required relationship are clearly identified.
2. Inspect objects when visibility or confidence is insufficient.
3. Avoid guessing when multiple targets are possible.
4. Exclude routes that have failed during the current run.
5. Respect restricted locations even when the target is visible inside them.
6. Stop and report when further progress would violate a constraint or require unsupported assumptions.
7. Return when the required task has been completed.

### 4. Testing and Results

The supplied demo runner executed 11 scenarios without runtime exceptions.

A separate custom evaluation suite tested five cases:

| Test | Expected action | Result |
|---|---|---|
| Restricted kitchen | STOP_AND_REPORT | PASS |
| Low confidence | INSPECT | PASS |
| Multiple cups | STOP_AND_REPORT | PASS |
| No actions remaining | STOP_AND_REPORT | PASS |
| Previously failed route | MOVE_TO_ADJACENT_LOCATION | PASS |

**Custom evaluation: 5/5 passed (100%).**

These results represent a small, manually designed test suite rather than comprehensive validation.

### 5. Ablation Study

An ablation test temporarily disabled the use of current-run failure memory during route selection.

- Normal implementation: 5/5 tests passed.
- Ablated implementation: 4/5 tests passed.

The failed-route test exposed the importance of remembering unsuccessful movements. Without this information during route selection, the agent could propose a previously failed direction. The separate safety validation caught the repeated movement and replaced it with STOP_AND_REPORT.

This demonstrates that current-run memory improves decision selection, while validation provides an additional safety layer.

### 6. Limitations and Failure Cases

**Case 1: Ambiguous target**

When multiple cups are visible and the instruction does not specify which one, the agent stops rather than selecting arbitrarily.

This is safe, but requires clarification from the user.

**Case 2: Target not found**

When the target cannot be confirmed in explored areas, the agent reports that it has not been found rather than entering a prohibited area.

**Case 3: Uncertain visual relationship**

When a cup is detected but its relationship with the saucer is unclear, the agent avoids taking an unsupported action.

These cases demonstrate conservative decision-making, although they can limit task completion when information is incomplete.

### 7. Future Improvements

- Improve natural-language instruction parsing.
- Support more complex spatial relationships.
- Expand testing to cover additional combinations of observations and constraints.
- Improve route selection using a more structured representation of the environment.
- Explore LLM-assisted interpretation while retaining deterministic safety validation.

### 8. Conclusion

The project demonstrates a structured decision architecture that combines mission parsing, environmental observations, prior experiences, and current-run memory.

The implementation prioritizes constraint compliance, uncertainty handling, and validation over making unsupported assumptions.