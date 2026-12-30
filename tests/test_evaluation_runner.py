from datetime import datetime
import json

from app.evaluation_runner import (
    load_test_cases,
    evaluate_response,
    classify_response,
    save_report,
)

import pytest


def test_load_evaluation_dataset():

    # Arrange and Act
    test_cases = load_test_cases()

    # Assert that we loaded three test cases
    assert len(test_cases) == 14

    # Verify each test case has the required fields
    for test in test_cases:

        assert "test_id" in test
        assert "question" in test
        assert "expected_ltv" in test

        # Verify required fields contain appropriate data
        assert isinstance(test["test_id"], str)
        assert isinstance(test["question"], str)
        assert (
            test["expected_ltv"] is None
            or isinstance(test["expected_ltv"], (int, float))
            or test["expected_ltv"] == "INSUFFICIENT_INFORMATION"
        )

        # Verify text fields aren't empty
        assert test["test_id"].strip()
        assert test["question"].strip()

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