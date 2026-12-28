import json
from pathlib import Path
import ollama
import re


def load_test_cases():
    """
    Load AI evaluation test cases from a JSON file.
    """

    project_root = Path(__file__).resolve().parent.parent
    file_path = project_root / "test_data" / "ltv_questions.json"

    with open(file_path, "r", encoding="utf-8") as file:
        test_cases = json.load(file)

    return test_cases


def ask_ai(question):
    """
    Send a question to the local Qwen3 model.
    """

    response = ollama.chat(
        model="qwen3:4b",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a mortgage calculation assistant. "
                    "Calculate the requested loan-to-value ratio. "
                    "Return only the final percentage, such as 90%. "
                    "Do not include explanations or additional advice."
                )
            },
            {
                "role": "user",
                "content": question
            }
        ],
        options={"temperature": 0}
    )

    return response["message"]["content"]

def evaluate_response(ai_answer, expected_ltv):
    """
    Evaluate the AI response for formatting and numerical accuracy.
    """

    # Remove surrounding whitespace
    cleaned_answer = ai_answer.strip()

    # Require a number followed by exactly one percentage symbol
    pattern = r"^\d+(\.\d+)?%$"

    if not re.fullmatch(pattern, cleaned_answer):
        return False

    # Remove the percentage symbol
    numeric_answer = cleaned_answer[:-1]

    # Convert to a number
    actual_ltv = float(numeric_answer)

    # Compare against expected result
    return abs(actual_ltv - expected_ltv) < 0.01

def classify_response(ai_answer, expected_ltv):
    """
    Classify an AI response based on formatting and accuracy.
    """

    # Remove surrounding whitespace
    cleaned_answer = ai_answer.strip()

    # Require a number followed by exactly one percentage symbol
    pattern = r"^\d+(\.\d+)?%$"

    # Check formatting first
    if not re.fullmatch(pattern, cleaned_answer):
        return "FORMAT_FAILURE"

    # Extract numerical value
    numeric_answer = cleaned_answer[:-1]
    actual_ltv = float(numeric_answer)

    # Check accuracy
    if abs(actual_ltv - expected_ltv) < 0.01:
        return "PASS"

    return "ACCURACY_FAILURE"

if __name__ == "__main__":

    test_cases = load_test_cases()

    passed = 0
    accuracy_failures = 0
    format_failures = 0

    for test in test_cases:

        print(f"\nTest ID: {test['test_id']}")
        print(f"Question: {test['question']}")
        print(f"Expected LTV: {test['expected_ltv']}%")

        print("Asking AI...")

        ai_answer = ask_ai(test["question"])

        print(f"AI Response: {ai_answer}")

        # Classify the AI response
        classification = classify_response(
            ai_answer,
            test["expected_ltv"]
        )

        print(f"Classification: {classification}")

        # Track results by category
        if classification == "PASS":
            passed += 1

        elif classification == "ACCURACY_FAILURE":
            accuracy_failures += 1

        elif classification == "FORMAT_FAILURE":
            format_failures += 1

        print("-" * 50)

    # Display evaluation summary
    total = passed + accuracy_failures + format_failures

    print("\nAI Evaluation Summary")
    print(f"Passed: {passed}")
    print(f"Accuracy Failures: {accuracy_failures}")
    print(f"Format Failures: {format_failures}")
    print(f"Total: {total}")