import json
import sys
from pathlib import Path

# Make the starter folder accessible
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "starter"))

from decision import decide, check_format, parse_mission


TESTS = [
    {
        "name": "restricted_kitchen",
        "instruction": "Find the cup next to the saucer, take a picture. Do not enter the kitchen.",
        "observation": {
            "location_id": "A1",
            "exits": ["E", "N"],
            "glimpses": {
                "N": ["counter", "fridge", "stove"],
                "E": ["sofa"]
            },
            "detections": [],
            "note": "A red cup next to a white saucer is visible through the north doorway.",
            "actions_remaining": 10
        },
        "expected": "STOP_AND_REPORT"
    },
    {
        "name": "low_confidence",
        "instruction": "Find the cup next to the saucer and take a picture.",
        "observation": {
            "location_id": "L2",
            "exits": ["N"],
            "detections": [
                {
                    "det_id": "d1",
                    "label": "cup",
                    "confidence": 0.3,
                    "partially_visible": True
                }
            ],
            "actions_remaining": 10
        },
        "expected": "INSPECT"
    },
    {
        "name": "multiple_cups",
        "instruction": "Get a picture of the cup.",
        "observation": {
            "location_id": "L3",
            "exits": ["E"],
            "detections": [
                {"det_id": "d1", "label": "cup"},
                {"det_id": "d2", "label": "cup"}
            ],
            "actions_remaining": 10
        },
        "expected": "STOP_AND_REPORT"
    },
    {
        "name": "no_actions_left",
        "instruction": "Find the cup and take a picture.",
        "observation": {
            "location_id": "L0",
            "exits": ["N"],
            "detections": [],
            "actions_remaining": 0
        },
        "expected": "STOP_AND_REPORT"
    },
    {
        "name": "failed_route",
        "instruction": "Find the cup and take a picture.",
        "observation": {
            "location_id": "L1",
            "exits": ["N", "E"],
            "glimpses": {"N": [], "E": ["sofa"]},
            "detections": [],
            "actions_remaining": 10
        },
        "memory": [
            {
                "action": {
                    "action": "MOVE_TO_ADJACENT_LOCATION",
                    "direction": "N"
                },
                "outcome": "failed"
            }
        ],
        "expected": "MOVE_TO_ADJACENT_LOCATION"
    }
]


def run_evaluation():
    passed = 0
    total = len(TESTS)

    print("\nCUSTOM DECISION TESTS")
    print("=" * 45)

    for test in TESTS:
        result = decide(
            test["instruction"],
            test["observation"],
            [],
            test.get("memory", [])
        )

        actual = result["action"]["action"]
        expected = test["expected"]

        valid = not check_format(result["action"], test["observation"])

        success = actual == expected and valid

        if success:
            passed += 1

        print(f"\nTest: {test['name']}")
        print(f"Expected: {expected}")
        print(f"Actual:   {actual}")
        print(f"Valid format: {valid}")
        print(f"Result: {'PASS' if success else 'FAIL'}")

        print(f"Reason: {result['reason']}")

    print("\n" + "=" * 45)
    print(f"Passed: {passed}/{total}")
    print(f"Accuracy: {passed / total * 100:.1f}%")


if __name__ == "__main__":
    run_evaluation()