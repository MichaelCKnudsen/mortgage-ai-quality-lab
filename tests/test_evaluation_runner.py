from datetime import datetime
import json

from app.evaluation_runner import (
    load_test_cases,
    evaluate_response,
    classify_response,
    save_report,
    summarize_results
)

import pytest


def test_load_evaluation_dataset():
    # Arrange and Act
    test_cases = load_test_cases()

    # Verify that the dataset is not empty
    assert len(test_cases) > 0

    # Verify required fields and their values
    for test_case in test_cases:
        assert "test_id" in test_case
        assert "question" in test_case
        assert "expected_ltv" in test_case

        # Verify text fields are nonempty strings
        assert isinstance(test_case["test_id"], str)
        assert isinstance(test_case["question"], str)

        assert test_case["test_id"].strip()
        assert test_case["question"].strip()

        # Verify expected LTV has an appropriate type or value
        expected_ltv = test_case["expected_ltv"]

        assert (
            expected_ltv is None
            or isinstance(expected_ltv, (int, float))
            or expected_ltv == "INSUFFICIENT_INFORMATION"
        )

    # Verify test IDs are unique
    test_ids = [test_case["test_id"] for test_case in test_cases]
    assert len(test_ids) == len(set(test_ids))

@pytest.mark.parametrize(
    "ai_answer, expected_ltv, expected_result",
    [
        ("90%", 90.0, True),
        ("80%", 80.0, True),
        ("110%", 110.0, True),
        ("85%", 90.0, False),
        ("Incorrect answer", 90.0, False),
        ("", 90.0, False),
        ("90.0%", 90.0, True),
        ("90", 90.0, False),
        ("90%%", 90.0, False),
        ("90% 80%", 90.0, False),
        ("The answer is 90%", 90.0, False),        
    ],
)
def test_evaluate_response(ai_answer, expected_ltv, expected_result):

    # Act
    result = evaluate_response(ai_answer, expected_ltv)

    # Assert
    assert result == expected_result

@pytest.mark.parametrize(
    "ai_answer, expected_ltv, expected_result",
    [
        ("0.0005%", 0.0005, True),
        ("0%", 0.0005, False),
        ("99.9995%", 99.9995, True),
        ("100%", 99.9995, False),
        ("100.0005%", 100.0005, True),
        ("100%", 100.0005, False),
        ("99.999999%", 99.999999, True),
        ("100%", 99.999999, False),
    ],
)
def test_boundary_value_accuracy(ai_answer, expected_ltv, expected_result):
    assert evaluate_response(ai_answer, expected_ltv) == expected_result

@pytest.mark.parametrize(
    "ai_answer, expected_ltv, expected_classification",
    [
        ("90%", 90.0, "PASS"),
        ("85%", 90.0, "ACCURACY_FAILURE"),
        ("90", 90.0, "FORMAT_FAILURE"),
        ("90%%", 90.0, "FORMAT_FAILURE"),
        ("Incorrect answer", 90.0, "FORMAT_FAILURE"),
        ("INVALID_INPUT", None, "PASS"),
        ("90%", None, "ACCURACY_FAILURE"),
        ("INVALID_INPUT", 90.0, "FORMAT_FAILURE"),
        ("INSUFFICIENT_INFORMATION", "INSUFFICIENT_INFORMATION", "PASS"),
        ("90%", "INSUFFICIENT_INFORMATION", "ACCURACY_FAILURE"),
        ("INSUFFICIENT_INFORMATION", 90.0, "FORMAT_FAILURE"),
        ("The final answer is 90%.", 90.0, "FORMAT_FAILURE"),
        ("The final answer is 85%.", 90.0, "ACCURACY_AND_FORMAT_FAILURE"),
        ("Calculation: 90%. Final answer: 100%.", 90.0, "ACCURACY_AND_FORMAT_FAILURE"),
        ("90% or possibly 85%.", 90.0, "FORMAT_FAILURE"),
    ],
)

def test_classify_response(
    ai_answer,
    expected_ltv,
    expected_classification
):
    # Act
    result = classify_response(ai_answer, expected_ltv)

    # Assert
    assert result == expected_classification

def test_save_report(tmp_path, monkeypatch):

    # Arrange
    results = [
        {
            "test_id": "LTV-AI-001",
            "expected_ltv": 90.0,
            "ai_response": "90%",
            "classification": "PASS"
        }
    ]

    summary = {
        "passed": 1,
        "accuracy_failures": 0,
        "format_failures": 0,
        "total": 1
    }

    # Redirect report output to a temporary directory
    # Create a temporary project structure
    fake_project = tmp_path / "project"
    fake_app = fake_project / "app"

    fake_app.mkdir(parents=True)

    # Redirect the evaluation runner's file location
    monkeypatch.setattr(
        "app.evaluation_runner.__file__",
        str(fake_app / "evaluation_runner.py")
    )

    # Act
    report_path = save_report(results, summary)

    # Assert
    assert report_path.exists()

    with open(report_path, "r", encoding="utf-8") as file:
        report_data = json.load(file)

    assert report_data["results"] == results
    assert report_data["summary"] == summary

    # Verify report metadata
    metadata = report_data["metadata"]

    # Verify model identification
    assert metadata["model"] == "qwen3:4b"

    # Verify evaluation type
    assert metadata["evaluation_type"] == "LTV Accuracy and Format Validation"

    # Verify timestamp exists and uses a valid ISO format
    timestamp = datetime.fromisoformat(metadata["timestamp_utc"])

    # Verify timestamp includes timezone information
    assert timestamp.tzinfo is not None

    # Verify historical report directory exists
    history_dir = report_path.parent / "history"

    assert history_dir.exists()
    assert history_dir.is_dir()

    # Verify exactly one historical report was created
    history_files = list(history_dir.glob("evaluation_*.json"))

    assert len(history_files) == 1

    # Load the historical report
    with open(history_files[0], "r", encoding="utf-8") as file:
        historical_data = json.load(file)

    # Verify historical and latest reports match
    assert historical_data == report_data

def test_summarize_results():
    # Arrange
    results = [
        {"classification": "PASS"},
        {"classification": "PASS"},
        {"classification": "ACCURACY_FAILURE"},
        {"classification": "FORMAT_FAILURE"},
        {"classification": "ACCURACY_AND_FORMAT_FAILURE"}
    ]

    # Act
    summary = summarize_results(results)

    # Assert
    assert summary == {
        "passed": 2,
        "accuracy_failures": 1,
        "format_failures": 1,
        "accuracy_and_format_failures": 1,
        "total": 5
    }

def test_summarize_empty_results():
    # Arrange
    results = []

    # Act
    summary = summarize_results(results)

    # Assert
    assert summary == {
        "passed": 0,
        "accuracy_failures": 0,
        "format_failures": 0,
        "accuracy_and_format_failures": 0,
        "total": 0
    }

def test_summarize_unknown_classification():
    # Arrange
    results = [
        {"classification": "UNKNOWN_FAILURE"}
    ]

    # Act and Assert
    with pytest.raises(
        ValueError,
        match="Unknown classification: UNKNOWN_FAILURE"
    ):
        summarize_results(results)

def test_summarize_missing_classification():
    # Arrange
    results = [
        {"test_id": "LTV-AI-001"}
    ]

    # Act and Assert
    with pytest.raises(KeyError, match="classification"):
        summarize_results(results)

def test_evaluate_response_exact_tolerance_boundary():
    # Arrange
    ai_answer = "90.0000001%"
    expected_ltv = 90.0

    # Act
    result = evaluate_response(ai_answer, expected_ltv)

    # Assert
    assert result is False

def test_classify_response_exact_tolerance_boundary():
    # Arrange
    ai_answer = "90.0000001%"
    expected_ltv = 90.0

    # Act
    classification = classify_response(ai_answer, expected_ltv)

    # Assert
    assert classification == "ACCURACY_FAILURE"

def test_classify_final_answer_exact_tolerance_boundary():
    # Arrange
    ai_answer = "The final answer is 90.0000001%."
    expected_ltv = 90.0

    # Act
    classification = classify_response(ai_answer, expected_ltv)

    # Assert
    assert classification == "ACCURACY_AND_FORMAT_FAILURE"

@pytest.mark.parametrize(
    "ai_answer, expected_result",
    [
        ("90.00000005%", True),   # Below tolerance
        ("90.00000020%", False),  # Above tolerance
    ],
)
def test_evaluate_response_tolerance_boundaries(
    ai_answer,
    expected_result
):
    # Arrange
    expected_ltv = 90.0

    # Act
    result = evaluate_response(ai_answer, expected_ltv)

    # Assert
    assert result is expected_result
