import pytest
from app.report_comparator import compare_reports, compare_test_results


def test_compare_identical_reports():

    # Arrange
    old_report = {
        "summary": {
            "passed": 3,
            "accuracy_failures": 0,
            "format_failures": 0
        }
    }

    new_report = {
        "summary": {
            "passed": 3,
            "accuracy_failures": 0,
            "format_failures": 0
        }
    }

    # Act
    result = compare_reports(old_report, new_report)

    # Assert
    assert result["passed_change"] == 0
    assert result["accuracy_failures_change"] == 0
    assert result["format_failures_change"] == 0

def test_compare_accuracy_regression():

    # Arrange
    old_report = {
        "summary": {
            "passed": 3,
            "accuracy_failures": 0,
            "format_failures": 0
        }
    }

    new_report = {
        "summary": {
            "passed": 2,
            "accuracy_failures": 1,
            "format_failures": 0
        }
    }

    # Act
    result = compare_reports(old_report, new_report)

    # Assert
    assert result["passed_change"] == -1
    assert result["accuracy_failures_change"] == 1
    assert result["format_failures_change"] == 0

def test_compare_individual_regression():

    # Arrange
    old_report = {
        "results": [
            {"test_id": "LTV-AI-001", "classification": "PASS"},
            {"test_id": "LTV-AI-002", "classification": "ACCURACY_FAILURE"},
            {"test_id": "LTV-AI-003", "classification": "PASS"}
        ]
    }

    new_report = {
        "results": [
            {"test_id": "LTV-AI-001", "classification": "ACCURACY_FAILURE"},
            {"test_id": "LTV-AI-002", "classification": "PASS"},
            {"test_id": "LTV-AI-003", "classification": "PASS"}
        ]
    }

    # Act
    changes = compare_test_results(old_report, new_report)

    # Assert
    assert len(changes) == 2

    assert {
        "test_id": "LTV-AI-001",
        "previous": "PASS",
        "current": "ACCURACY_FAILURE"
    } in changes

    assert {
        "test_id": "LTV-AI-002",
        "previous": "ACCURACY_FAILURE",
        "current": "PASS"
    } in changes

def test_compare_missing_and_new_tests():

    # Arrange
    old_report = {
        "results": [
            {"test_id": "LTV-AI-001", "classification": "PASS"},
            {"test_id": "LTV-AI-002", "classification": "ACCURACY_FAILURE"},
            {"test_id": "LTV-AI-003", "classification": "PASS"}
        ]
    }

    new_report = {
        "results": [
            {"test_id": "LTV-AI-001", "classification": "PASS"},
            {"test_id": "LTV-AI-003", "classification": "PASS"},
            {"test_id": "LTV-AI-004", "classification": "PASS"}
        ]
    }

    # Act
    changes = compare_test_results(old_report, new_report)

    # Assert that a missing test is identified
    assert {
        "test_id": "LTV-AI-002",
        "previous": "ACCURACY_FAILURE",
        "current": "MISSING"
    } in changes

    # Assert that a new test is identified
    assert {
        "test_id": "LTV-AI-004",
        "previous": "NEW",
        "current": "PASS"
    } in changes

def test_compare_new_failure_classification():
    # Arrange: Historical report using the original classifications
    old_report = {
        "summary": {
            "passed": 2,
            "accuracy_failures": 0,
            "format_failures": 1,
            "total": 3
        }
    }

    # New report includes the fourth classification
    new_report = {
        "summary": {
            "passed": 1,
            "accuracy_failures": 0,
            "format_failures": 1,
            "accuracy_and_format_failures": 1,
            "total": 3
        }
    }

    # Act
    comparison = compare_reports(old_report, new_report)

    # Assert
    assert comparison["passed_change"] == -1
    assert comparison["accuracy_failures_change"] == 0
    assert comparison["format_failures_change"] == 0
    assert comparison["accuracy_and_format_failures_change"] == 1

def test_compare_duplicate_test_ids():
    # Arrange
    old_report = {
        "results": [
            {"test_id": "LTV-AI-001", "classification": "PASS"},
            {"test_id": "LTV-AI-001", "classification": "ACCURACY_FAILURE"}
        ]
    }

    new_report = {
        "results": [
            {"test_id": "LTV-AI-001", "classification": "PASS"}
        ]
    }

    # Act and Assert
    with pytest.raises(ValueError, match="Duplicate test_id"):
        compare_test_results(old_report, new_report)

def test_compare_missing_classification():
    # Arrange
    old_report = {
        "results": [
            {"test_id": "LTV-AI-001", "classification": "PASS"}
        ]
    }

    new_report = {
        "results": [
            {"test_id": "LTV-AI-001"}
        ]
    }

    # Act and Assert
    with pytest.raises(ValueError, match="Missing classification"):
        compare_test_results(old_report, new_report)

def test_compare_missing_test_id():
    # Arrange
    old_report = {
        "results": [
            {"test_id": "LTV-AI-001", "classification": "PASS"}
        ]
    }

    new_report = {
        "results": [
            {"classification": "PASS"}
        ]
    }

    # Act and Assert
    with pytest.raises(ValueError, match="Missing test_id"):
        compare_test_results(old_report, new_report)

def test_compare_invalid_classification():
    # Arrange
    old_report = {
        "results": [
            {"test_id": "LTV-AI-001", "classification": "PASS"}
        ]
    }

    new_report = {
        "results": [
            {"test_id": "LTV-AI-001", "classification": "UNKNOWN"}
        ]
    }

    # Act and Assert
    with pytest.raises(ValueError, match="Invalid classification"):
        compare_test_results(old_report, new_report)

def test_compare_empty_reports():
    # Arrange
    old_report = {
        "results": []
    }

    new_report = {
        "results": []
    }

    # Act
    changes = compare_test_results(old_report, new_report)

    # Assert
    assert changes == []

def test_compare_missing_results_field():
    # Arrange
    old_report = {
        "results": []
    }

    new_report = {}

    # Act and Assert
    with pytest.raises(ValueError, match="Missing results"):
        compare_test_results(old_report, new_report)

def test_compare_invalid_results_type():
    # Arrange
    old_report = {
        "results": []
    }

    new_report = {
        "results": "INVALID_DATA"
    }

    # Act and Assert
    with pytest.raises(ValueError, match="Invalid results type"):
        compare_test_results(old_report, new_report)

def test_compare_invalid_scenario_type():
    # Arrange
    old_report = {
        "results": []
    }

    new_report = {
        "results": [
            "INVALID_SCENARIO"
        ]
    }

    # Act and Assert
    with pytest.raises(ValueError, match="Invalid scenario type"):
        compare_test_results(old_report, new_report)

def test_compare_invalid_test_id_type():
    # Arrange
    old_report = {
        "results": []
    }

    new_report = {
        "results": [
            {"test_id": 123, "classification": "PASS"}
        ]
    }

    # Act and Assert
    with pytest.raises(ValueError, match="Invalid test_id type"):
        compare_test_results(old_report, new_report)

def test_compare_invalid_classification_type():
    # Arrange
    old_report = {
        "results": []
    }

    new_report = {
        "results": [
            {"test_id": "LTV-AI-001", "classification": 123}
        ]
    }

    # Act and Assert
    with pytest.raises(ValueError, match="Invalid classification type"):
        compare_test_results(old_report, new_report)