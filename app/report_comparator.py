import json
from pathlib import Path


def load_report(file_path):
    """
    Load a historical AI evaluation report.
    """

    file_path = Path(file_path)

    with open(file_path, "r", encoding="utf-8") as file:
        report = json.load(file)

    return report

def compare_reports(old_report, new_report):
    """
    Compare summary statistics between two AI evaluation reports.
    """

    old_summary = old_report["summary"]
    new_summary = new_report["summary"]

    comparison = {
        "passed_change": new_summary["passed"] - old_summary["passed"],
        "accuracy_failures_change": (
            new_summary["accuracy_failures"]
            - old_summary["accuracy_failures"]
        ),
        "format_failures_change": (
            new_summary["format_failures"]
            - old_summary["format_failures"]
        ),
        "accuracy_and_format_failures_change": (
            new_summary.get("accuracy_and_format_failures", 0)
            - old_summary.get("accuracy_and_format_failures", 0)
        ),
    }

    return comparison

def compare_test_results(old_report, new_report):
    """
    Identify changed, newly added, and missing AI evaluation tests.
    Validate required fields, duplicate IDs, and classifications.
    """

    valid_classifications = {
        "PASS",
        "ACCURACY_FAILURE",
        "FORMAT_FAILURE",
        "ACCURACY_AND_FORMAT_FAILURE"
    }

    def build_results_lookup(report):
        """
        Build a lookup of test classifications.
        Reject duplicate IDs, missing fields, and invalid classifications.
        """
        results = {}

        if "results" not in report:
            raise ValueError("Missing results field in evaluation report")

        if not isinstance(report["results"], list):
            raise ValueError("Invalid results type: expected a list")

        for test in report["results"]:

            # Validate scenario data type
            if not isinstance(test, dict):
                raise ValueError("Invalid scenario type: expected a dictionary")

            # Validate required test ID
            if "test_id" not in test:
                raise ValueError("Missing test_id in evaluation report")

            test_id = test["test_id"]

            # Validate test ID data type
            if not isinstance(test_id, str):
                raise ValueError(
                    f"Invalid test_id type: expected a string, "
                    f"got {type(test_id).__name__}"
                )

            # Detect duplicate test IDs
            if test_id in results:
                raise ValueError(f"Duplicate test_id: {test_id}")

            # Validate required classification
            if "classification" not in test:
                raise ValueError(
                    f"Missing classification for test_id: {test_id}"
                )

            classification = test["classification"]

            # Validate classification data type
            if not isinstance(classification, str):
                raise ValueError(
                    f"Invalid classification type for test_id {test_id}: "
                    f"expected a string, got {type(classification).__name__}"
                )

            # Reject unsupported classification values
            if classification not in valid_classifications:
                raise ValueError(
                    f"Invalid classification for test_id {test_id}: "
                    f"{classification}"
                )

            results[test_id] = classification

        return results

    old_results = build_results_lookup(old_report)
    new_results = build_results_lookup(new_report)

    changes = []

    # Identify changed and newly added tests
    for test_id, new_classification in new_results.items():

        if test_id not in old_results:

            changes.append({
                "test_id": test_id,
                "previous": "NEW",
                "current": new_classification
            })

        elif old_results[test_id] != new_classification:

            changes.append({
                "test_id": test_id,
                "previous": old_results[test_id],
                "current": new_classification
            })

    # Identify tests missing from the newer report
    for test_id, old_classification in old_results.items():

        if test_id not in new_results:

            changes.append({
                "test_id": test_id,
                "previous": old_classification,
                "current": "MISSING"
            })

    return changes

if __name__ == "__main__":

    # Locate the historical reports directory
    project_root = Path(__file__).resolve().parent.parent
    history_dir = project_root / "reports" / "history"

    # Find historical reports
    report_files = sorted(history_dir.glob("evaluation_*.json"))

    print(f"Historical reports found: {len(report_files)}")

    if len(report_files) < 2:
        print("At least two reports are required for comparison.")

    else:
        # Load the two most recent reports
        old_report = load_report(report_files[-2])
        new_report = load_report(report_files[-1])

        # Compare evaluation results
        comparison = compare_reports(old_report, new_report)

        # Compare individual test classifications
        test_changes = compare_test_results(old_report, new_report)

        # Display comparison
        print("\nAI Evaluation Comparison")
        print(f"Previous Report: {report_files[-2].name}")
        print(f"Current Report: {report_files[-1].name}")

        print(f"Passed Change: {comparison['passed_change']}")
        print(
            f"Accuracy Failures Change: "
            f"{comparison['accuracy_failures_change']}"
        )
        print(
            f"Format Failures Change: "
            f"{comparison['format_failures_change']}"
        )
        print(
            f"Accuracy and Format Failures Change: "
            f"{comparison['accuracy_and_format_failures_change']}"
        )

        print("\nIndividual Test Changes")

        if not test_changes:
            print("No individual test classification changes detected.")

        else:
            for change in test_changes:
                print(
                    f"{change['test_id']}: "
                    f"{change['previous']} -> {change['current']}"
                )
