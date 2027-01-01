import json
from pathlib import Path
import ollama
import re
from datetime import datetime, timezone
from decimal import Decimal

# Maximum permitted difference in LTV percentage points
LTV_TOLERANCE = 0.0000001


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
    Send a mortgage question to the local Qwen3 model.
    """
    
    response = ollama.chat(
        model="qwen3:4b",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a mortgage calculation assistant. "
                    "Calculate the requested loan-to-value ratio (LTV). "
                    "If the property value is zero or negative, return exactly INVALID_INPUT. "
                    "If the loan amount is negative, return exactly INVALID_INPUT. "
                    "If the loan amount or property value is missing, "
                    "return exactly INSUFFICIENT_INFORMATION. "
                    "Otherwise, return only the final LTV percentage, such as 90%. "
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

    # Convert to Decimal for precise numerical comparisons
    actual_ltv = Decimal(numeric_answer)
    expected_value = Decimal(str(expected_ltv))
    tolerance = Decimal(str(LTV_TOLERANCE))

    # Compare against expected result
    return abs(actual_ltv - expected_value) < tolerance

def classify_response(ai_answer, expected_ltv):
    """
    Classify an AI response based on formatting and accuracy.

    Expected outcomes:
    - Numeric value: Valid LTV calculation
    - None: Invalid mortgage input
    - "INSUFFICIENT_INFORMATION": Missing required information
    """

    cleaned_answer = ai_answer.strip()

    # Handle invalid mortgage scenarios
    if expected_ltv is None:

        if cleaned_answer == "INVALID_INPUT":
            return "PASS"

        if re.fullmatch(r"^\d+(\.\d+)?%$", cleaned_answer):
            return "ACCURACY_FAILURE"

        return "FORMAT_FAILURE"

    # Handle insufficient information scenarios
    if expected_ltv == "INSUFFICIENT_INFORMATION":

        if cleaned_answer == "INSUFFICIENT_INFORMATION":
            return "PASS"

        if re.fullmatch(r"^\d+(\.\d+)?%$", cleaned_answer):
            return "ACCURACY_FAILURE"

        return "FORMAT_FAILURE"

    # Handle valid numerical LTV scenarios
    pattern = r"^\d+(\.\d+)?%$"

    if not re.fullmatch(pattern, cleaned_answer):

        # Look for an explicitly identified final answer.
        final_answer_pattern = (
            r"(?:the\s+)?final\s+answer\s*(?:is|:)\s*"
            r"(\d+(?:\.\d+)?)%"
        )

        matches = re.findall(
            final_answer_pattern,
            cleaned_answer,
            flags=re.IGNORECASE
        )

        # Only classify numerical accuracy when exactly one
        # explicit final answer is identifiable.
        if len(matches) == 1:
            final_ltv = Decimal(matches[0])
            expected_value = Decimal(str(expected_ltv))
            tolerance = Decimal(str(LTV_TOLERANCE))

            if abs(final_ltv - expected_value) >= tolerance:
                return "ACCURACY_AND_FORMAT_FAILURE"

        return "FORMAT_FAILURE"

    numeric_answer = cleaned_answer[:-1]
    actual_ltv = Decimal(numeric_answer)
    expected_value = Decimal(str(expected_ltv))
    tolerance = Decimal(str(LTV_TOLERANCE))

    if abs(actual_ltv - expected_value) < tolerance:
        return "PASS"

    return "ACCURACY_FAILURE"

def save_report(results, summary):
    """
    Save the latest AI evaluation report and a historical copy.
    """

    # Locate the reports directory
    project_root = Path(__file__).resolve().parent.parent
    reports_dir = project_root / "reports"

    # Create reports and history directories
    reports_dir.mkdir(exist_ok=True)

    history_dir = reports_dir / "history"
    history_dir.mkdir(exist_ok=True)

    # Generate a UTC timestamp
    timestamp = datetime.now(timezone.utc)

    # Build the report data
    report_data = {
        "metadata": {
            "model": "qwen3:4b",
            "timestamp_utc": timestamp.isoformat(),
            "evaluation_type": "LTV Accuracy and Format Validation"
        },
        "results": results,
        "summary": summary
    }

    # Save the latest evaluation report
    report_path = reports_dir / "evaluation_results.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report_data, file, indent=4)

    # Save a timestamped historical copy
    history_filename = (
        f"evaluation_{timestamp.strftime('%Y%m%d_%H%M%S_%f')}.json"
    )

    history_path = history_dir / history_filename

    with open(history_path, "w", encoding="utf-8") as file:
        json.dump(report_data, file, indent=4)

    return report_path

def summarize_results(results):
    """
    Calculate evaluation summary counts from individual results.
    """

    summary = {
        "passed": 0,
        "accuracy_failures": 0,
        "format_failures": 0,
        "accuracy_and_format_failures": 0,
        "total": len(results)
    }

    classification_keys = {
        "PASS": "passed",
        "ACCURACY_FAILURE": "accuracy_failures",
        "FORMAT_FAILURE": "format_failures",
        "ACCURACY_AND_FORMAT_FAILURE": "accuracy_and_format_failures"
    }

    for result in results:
        classification = result["classification"]

        if classification not in classification_keys:
            raise ValueError(
                f"Unknown classification: {classification}"
            )

        summary[classification_keys[classification]] += 1

    return summary

if __name__ == "__main__":

    test_cases = load_test_cases()

    results = []

    for test in test_cases:

        print(f"\nTest ID: {test['test_id']}")
        print(f"Question: {test['question']}")
        print(f"Expected LTV: {test['expected_ltv']}%")

        print("Asking AI...")

        ai_answer = ask_ai(test["question"])

        print(f"AI Response: {ai_answer}")

        classification = classify_response(
            ai_answer,
            test["expected_ltv"]
        )

        print(f"Classification: {classification}")

        # Record individual evaluation result
        results.append({
            "test_id": test["test_id"],
            "question": test["question"],
            "expected_ltv": test["expected_ltv"],
            "ai_response": ai_answer,
            "classification": classification
        })

        print("-" * 50)

    summary = summarize_results(results)

    print("\nAI Evaluation Summary")
    print(f"Passed: {summary['passed']}")
    print(f"Accuracy Failures: {summary['accuracy_failures']}")
    print(f"Format Failures: {summary['format_failures']}")
    print(f"Accuracy and Format Failures: {summary['accuracy_and_format_failures']}")
    print(f"Total: {summary['total']}")

    # Save evaluation results
    report_path = save_report(results, summary)

    print(f"\nReport saved to: {report_path}")
