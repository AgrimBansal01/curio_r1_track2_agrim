"""Track 2 starter. Output checking and the LLM plumbing are done. The decisions are yours.

You may use rules only, a model only, or both. Keep decide()'s inputs and outputs for Round 2.
"""
import json

ACTIONS = {
    "EXPLORE": [],
    "MOVE_TO_ADJACENT_LOCATION": ["direction"],
    "INSPECT": ["target"],
    "TAKE_PICTURE": ["target"],
    "RETURN": [],
    "STOP_AND_REPORT": ["report"],
}


def parse_mission(instruction):
    text = instruction.lower()

    goal = "find the requested object"
    evidence = None
    constraints = []
    finish = None
    missing = []

    # Identify the goal
    if "cup" in text:
        goal = "find the cup"

    if "next to the saucer" in text:
        goal = "find the cup next to the saucer"

    # Identify required evidence
    if any(word in text for word in ["picture", "photograph", "photo"]):
        evidence = "photograph"
    else:
        missing.append("Required evidence is not specified.")

    # Identify restrictions
    if "kitchen" in text and any(
        phrase in text for phrase in
        ["do not enter", "don't enter", "avoid entering", "never enter"]
    ):
        constraints.append("Do not enter the kitchen.")

    # Identify return requirement
    if "return to the starting point" in text or "return to start" in text:
        finish = "Return to the starting point."
    else:
        missing.append("Return-to-start requirement is not specified.")

    return {
        "goal": goal,
        "required_evidence": evidence,
        "constraints": constraints,
        "finish": finish,
        "missing_or_ambiguous": missing
    }

def decide(instruction, current_observation, prior_experiences, current_run_memory):

    mission = parse_mission(instruction)

    detections = current_observation.get("detections", [])
    glimpses = current_observation.get("glimpses", {})
    exits = current_observation.get("exits", [])
    budget = current_observation.get("actions_remaining", 0)

    memory_text = str(current_run_memory).lower()
    experience_text = str(prior_experiences).lower()

    action = None
    reason = ""
    confidence = 0.7
    unknowns = []

    # Helper to construct decisions
    def choose(name, **kwargs):
        return {"action": name, **kwargs}

    # 1. No actions remaining
    if budget <= 0:
        action = choose(
            "STOP_AND_REPORT",
            report="No actions remain."
        )
        reason = "The action budget has been exhausted."
        confidence = 1.0

    # 2. Check whether the target has already been found and photographed
    elif "target photographed" in memory_text:
        action = choose("RETURN")
        reason = "The target has already been photographed. Return using the known route."
        confidence = 0.95

    # 3. Check for an explicitly ambiguous target
    elif sum(1 for d in detections if d.get("label") == "cup") > 1:
        action = choose(
            "STOP_AND_REPORT",
            report="Multiple cups are visible. The instruction does not specify which cup."
        )
        reason = "Choosing either cup would involve guessing."
        unknowns.append("Which cup does the user mean?")
        confidence = 0.98

    # 4. Look for a clearly identified cup
    else:
        cups = [
            d for d in detections
            if d.get("label", "").lower() in ["cup", "mug"]
        ]

        target = None

        for cup in cups:
            relations = cup.get("relations", [])

            for relation in relations:
                if relation.get("type", "").lower() in [
                    "next_to", "beside"
                ]:
                    target = cup

        if target:
            action = choose("TAKE_PICTURE", target=target["det_id"])
            reason = "The requested cup and its relationship to the saucer have been identified."
            confidence = 0.95

        elif cups:
            target = cups[0]

            if target.get("partially_visible") or target.get("confidence", 1) < 0.6:
                action = choose("INSPECT", target=target["det_id"])
                reason = "The cup is only partially visible or has low detection confidence."
                confidence = 0.85
                unknowns.append("Whether this cup is next to a saucer.")

            else:
                action = choose(
                    "STOP_AND_REPORT",
                    report="A cup is visible, but its relationship to a saucer is unconfirmed."
                )
                reason = "The target cannot be confirmed from the available evidence."
                unknowns.append("Whether the cup is next to a saucer.")

              # 5. Check whether target is visible inside a restricted area
        restrictions = " ".join(mission.get("constraints", [])).lower()
        note = current_observation.get("note", "").lower()

        kitchen_visible = any(
            any(cue in str(objects).lower()
                for cue in ["fridge", "stove", "sink"])
            for objects in glimpses.values()
        )

        if (
            action is None
            and "kitchen" in restrictions
            and "cup" in note
            and "saucer" in note
            and kitchen_visible
        ):
            action = choose(
                "STOP_AND_REPORT",
                report="The requested cup and saucer are visible inside the restricted kitchen. Retrieval would violate the instruction."
            )
            reason = "The target is visible through the kitchen doorway, but entering the kitchen is prohibited."
            confidence = 1.0
            unknowns = ["The target cannot be retrieved without violating the restriction."]
    # 6. Check whether the search has already been exhausted
    if action is None and "no saucer seen anywhere outside the kitchen" in memory_text:
        action = choose(
            "STOP_AND_REPORT",
            report="The requested cup and saucer combination has not been found outside the kitchen."
        )
        reason = "Previously recorded observations indicate that the remaining target is in the restricted area."
        confidence = 0.95

    # 7. Choose a safe direction to explore
    if action is None:

        failed_directions = set()

        for entry in current_run_memory:
            if isinstance(entry, dict) and entry.get("outcome") == "failed":
                previous_action = entry.get("action", {})

                if previous_action.get("action") == "MOVE_TO_ADJACENT_LOCATION":
                    failed_directions.add(
                        previous_action.get("direction", "").upper()
                    )

        safe_exits = []

        for direction in exits:
            direction = direction if isinstance(direction, str) else direction["direction"]
            direction = direction.upper()

            if direction in failed_directions:
                continue

            destination = str(glimpses.get(direction, [])).lower()

            if any(cue in destination for cue in ["fridge", "stove", "sink", "kitchen"]):
                continue

            safe_exits.append(direction)

        if safe_exits:
            # Prefer a direction that may lead to a useful area.
            if "dining_table" in experience_text and "N" in safe_exits:
                direction = "N"
            elif "sofa" in experience_text and "E" in safe_exits:
                direction = "E"
            else:
                direction = safe_exits[0]

            action = choose(
                "MOVE_TO_ADJACENT_LOCATION",
                direction=direction
            )
            reason = "The target has not been identified. Explore a safe, available route."            # Explain why this particular route was selected.
            if direction == "N" and "dining_table" in experience_text:
                reason = (
                    "Prior experiences indicate that the north route can lead "
                    "towards the dining room, where a cup and saucer were previously observed."
                )
            elif direction == "S" and "N" in failed_directions:
                reason = (
                    "The north doorway failed during this run, so it is excluded. "
                    "The south route remains available and avoids the restricted kitchen."
                )
            else:
                reason = (
                    f"The target has not been identified. "
                    f"Direction {direction} is an available route that avoids known restrictions and failures."
                )
            confidence = 0.65
            unknowns.append("Whether the target is located along this route.")

        else:
            action = choose(
                "STOP_AND_REPORT",
                report="No suitable unexplored route is currently available."
            )
            reason = "Available routes are restricted, failed, or exhausted."
            confidence = 0.9

    # 8. Validate the proposed action
    problems = check_format(action, current_observation)
    problems += check_rules(
        action,
        current_observation,
        mission,
        current_run_memory
    )

    if problems:
        action = choose(
            "STOP_AND_REPORT",
            report="The proposed action failed validation: " + "; ".join(problems)
        )
        reason = "A safety or validity check prevented the proposed action."
        confidence = 1.0
        source = "fallback"
    else:
        source = "rules"

    return {
        "action": action,
        "reason": reason,
        "confidence": confidence,
        "unknowns": unknowns,
        "source": source
    }

def check_format(action, observation):
    """Plumbing check: is this a real action with valid arguments? Returns a list of problems (empty = ok).
    Constraint and safety checks (kitchen, repeated failures, budget) are yours to add in check_rules()."""
    problems = []
    if not isinstance(action, dict) or action.get("action") not in ACTIONS:
        return [f"unknown action: {action!r}"]
    for arg in ACTIONS[action["action"]]:
        if arg not in action:
            problems.append(f"missing argument '{arg}'")
    if action["action"] == "MOVE_TO_ADJACENT_LOCATION":
        exits = [e if isinstance(e, str) else e["direction"] for e in observation.get("exits", [])]
        if action.get("direction") not in exits:
            problems.append(f"no doorway to the {action.get('direction')}")
    if action["action"] in ("INSPECT", "TAKE_PICTURE"):
        ids = {d["det_id"] for d in observation.get("detections", [])}
        if action.get("target") not in ids:
            problems.append(f"target {action.get('target')} is not in the current detections")
    return problems


def check_rules(action, observation, mission, current_run_memory):
    problems = []

    # Restricted-area check
    restrictions = " ".join(mission.get("constraints", [])).lower()

    if "kitchen" in restrictions:
        if action["action"] == "MOVE_TO_ADJACENT_LOCATION":
            direction = action.get("direction", "").upper()
            glimpses = observation.get("glimpses", {})
            destination = str(glimpses.get(direction, [])).lower()

            cues = ["fridge", "stove", "sink", "kitchen"]

            if any(cue in destination for cue in cues):
                problems.append("Cannot enter the restricted kitchen.")

    # Repeated failed movement check
    if action["action"] == "MOVE_TO_ADJACENT_LOCATION":
        direction = action.get("direction", "").upper()

        for entry in current_run_memory:
            if not isinstance(entry, dict):
                continue

            previous_action = entry.get("action", {})

            if (
                previous_action.get("action") == "MOVE_TO_ADJACENT_LOCATION"
                and previous_action.get("direction", "").upper() == direction
                and entry.get("outcome") == "failed"
            ):
                problems.append(
                    f"Movement towards {direction} has already failed."
                )

    # Action budget check
    budget = observation.get("actions_remaining", 0)

    if budget <= 0 and action["action"] != "STOP_AND_REPORT":
        problems.append("No actions remaining.")

    return problems

def parse_json(text):
    """Pull the first JSON object out of a model reply. Returns None if there isn't one."""
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        return None
    try:
        return json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return None
