from app.evaluation_runner import (
    load_test_cases,
    evaluate_response,
    classify_response,
)

import pytest

def test_load_evaluation_dataset():

    # Arrange and Act
    test_cases = load_test_cases()

    # Assert that we loaded three test cases
    assert len(test_cases) == 3

    # Verify each test case has the required fields
    for test in test_cases:

        assert "test_id" in test
        assert "question" in test
        assert "expected_ltv" in test

        # Verify required fields contain appropriate data
        assert isinstance(test["test_id"], str)
        assert isinstance(test["question"], str)
        assert isinstance(test["expected_ltv"], (int, float))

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
