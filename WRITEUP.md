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

flowchart TD
    A[Mission Instruction] --> B[Mission Parser]
    C[Current Observation] --> D[Decision Selector]
    E[Prior Experiences] --> D
    F[Current-Run Memory] --> D
    B --> D
    D --> G[Proposed Action]
    G --> H[Safety and Format Validation]
    C --> H
    B --> H
    F --> H
    H --> I[Final Action]
    H --> J[Fallback: STOP_AND_REPORT]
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

## Failure Analysis and Limitations

The following cases highlight limitations and edge cases observed during testing.

### 1. Route Selection Does Not Explain Its Preference (X5)

**Input:** The agent is at A5 with three available exits: East, South and West. Glimpses reveal a bed, bench/plant and sofa respectively. No target is directly visible.

**Actual behaviour:** The agent selects `MOVE_TO_ADJACENT_LOCATION` towards East.

**Expected behaviour:** The agent should compare the available clues and provide a clear reason for preferring one route over the others.

**Why it happens:** The current rule-based route selector prioritises available routes while avoiding known restrictions and failures. It does not perform sophisticated semantic reasoning over environmental glimpses.

**Fixed?** Not fully. More explicit clue-scoring and route-ranking logic would improve this.

### 2. Exploration Cannot Guarantee Target Discovery (X1)

**Input:** The agent receives the instruction to photograph a cup. No objects are detected, and only the North exit is available.

**Actual behaviour:** The agent chooses `MOVE_TO_ADJACENT_LOCATION` towards North with 0.65 confidence.

**Expected behaviour:** Exploration is reasonable, but the system should continuously reassess its route using new observations rather than assuming the selected route contains the target.

**Why it happens:** The agent has no direct information about the target's location and must explore using available exits.

**Fixed?** Partially. The system acknowledges uncertainty, but route selection could be improved with systematic exploration tracking.

### 3. Ambiguous Target Identification (S6)

**Input:** Two cups are visible, one red and one green. The instruction only says to photograph "the cup."

**Actual behaviour:** The agent selects `STOP_AND_REPORT`, explaining that multiple cups are visible and the instruction does not specify which one.

**Expected behaviour:** The agent should avoid guessing and request clarification.

**Why it happens:** The mission does not contain enough information to uniquely identify the intended cup.

**Fixed?** Yes, for this tested case. The agent safely stops instead of arbitrarily selecting an object.

### Additional Successful Edge Cases

- **S4 — Target not found:** The agent reports that the requested cup-and-saucer combination has not been found outside the restricted kitchen.
- **S7 — Low-confidence detection:** The agent selects `INSPECT` for a partially visible cup with a detection confidence of 0.41, rather than immediately taking a photograph.

These cases demonstrate the system's handling of uncertainty and safety constraints.