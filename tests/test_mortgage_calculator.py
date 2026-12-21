from app.mortgage_calculator import calculate_ltv

def test_ltv_calculation():

    # Arrange
    loan_amount = 180000
    property_value = 200000

    # Act
    result = calculate_ltv(loan_amount, property_value)

    # Assert
    assert result == 90.0