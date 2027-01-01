import pytest

from app.mortgage_calculator import calculate_ltv


# ---------------------------------------
# TEST 1: Valid LTV Calculations
# ---------------------------------------

@pytest.mark.parametrize(
    "loan_amount, property_value, expected_ltv",
    [
        (180000, 200000, 90.0),
        (160000, 200000, 80.0),
        (100000, 200000, 50.0),
        (200000, 200000, 100.0),
        (0, 200000, 0.0),
        (220000, 200000, 110.0),
    ],
)
def test_ltv_calculation(loan_amount, property_value, expected_ltv):

    # Act
    result = calculate_ltv(loan_amount, property_value)

    # Assert
    assert result == pytest.approx(expected_ltv)


# ---------------------------------------
# TEST 2: Invalid LTV Inputs
# ---------------------------------------

@pytest.mark.parametrize(
    "loan_amount, property_value",
    [
        (180000, 0),
        (-180000, 200000),
        (180000, -200000),
    ],
)
def test_ltv_invalid_inputs(loan_amount, property_value):

    # Verify that invalid inputs raise ValueError
    with pytest.raises(ValueError):
        calculate_ltv(loan_amount, property_value)
