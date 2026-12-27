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

if __name__ == "__main__":

    test_cases = load_test_cases()

    passed = 0
    failed = 0

    for test in test_cases:

        print(f"\nTest ID: {test['test_id']}")
        print(f"Question: {test['question']}")
        print(f"Expected LTV: {test['expected_ltv']}%")

        print("Asking AI...")

        ai_answer = ask_ai(test["question"])

        print(f"AI Response: {ai_answer}")

        # Evaluate the AI response
        result = evaluate_response(
            ai_answer,
            test["expected_ltv"]
        )

        if result:
            print("Result: PASS")
            passed += 1
        else:
            print("Result: FAIL")
            failed += 1

        print("-" * 50)

    # Display evaluation summary
    print("\nAI Evaluation Summary")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Total: {passed + failed}")