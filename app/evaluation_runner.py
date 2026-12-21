import json
from pathlib import Path


def load_test_cases():
    """
    Load AI evaluation test cases from a JSON file.
    """

    # Find the project's root directory
    project_root = Path(__file__).resolve().parent.parent

    # Locate the evaluation dataset
    file_path = project_root / "test_data" / "ltv_questions.json"

    # Open and read the JSON file
    with open(file_path, "r", encoding="utf-8") as file:
        test_cases = json.load(file)

    return test_cases


if __name__ == "__main__":

    # Load our evaluation questions
    test_cases = load_test_cases()

    # Display each test case
    for test in test_cases:

        print(f"Test ID: {test['test_id']}")
        print(f"Question: {test['question']}")
        print(f"Expected LTV: {test['expected_ltv']}%")
        print("-" * 50)