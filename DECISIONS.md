# Design Decisions

## 1. Rule-Based Architecture Instead of LLM Integration
A deterministic, rule-based approach was selected for the implementation.

This makes decisions predictable, easier to test, and easier to validate against the task constraints.

An LLM-assisted approach remains a possible future improvement.

## 2. Current-Run Memory Takes Priority
Failed movements during the current run are excluded from future route selection.

A route that worked in a previous experience should not automatically be retried after it has failed in the current environment.

## 3. Stop Rather Than Guess
When multiple possible targets exist or an important relationship is uncertain, the agent chooses STOP_AND_REPORT instead of making an unsupported assumption.

## 4. Restrictions Override Task Completion
The agent must respect explicit restrictions, even when following them prevents retrieval of the requested target.

For example, a visible target inside a prohibited kitchen does not justify entering it.

## 5. Validation Before Returning an Action
Every selected action is checked against the expected format and safety rules.

Invalid or unsafe decisions are replaced with a safe fallback.

## 6. Conservative Handling of Uncertainty
INSPECT is preferred when an object is only partially visible or has low detection confidence.

The agent avoids treating uncertain observations as confirmed facts.

## Alternatives Considered and Rejected

1. **External LLM-based decision-making:** Considered using an LLM to select actions. Rejected for the final implementation because it would add setup complexity and make decisions less predictable. A rule-based approach was easier to test within the available time.

2. **Always exploring when uncertain:** Rejected because exploration can waste the limited action budget. The system instead inspects uncertain targets or stops when it cannot safely decide.

3. **Blindly following prior experiences:** Rejected because earlier observations may be outdated or irrelevant. Current observations and current-run failures take priority.

4. **Always choosing task completion over restrictions:** Rejected because safety constraints, such as not entering the kitchen, must override task completion.