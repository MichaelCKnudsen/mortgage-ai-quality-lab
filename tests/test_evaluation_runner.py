from app.evaluation_runner import load_test_cases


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