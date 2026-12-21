def calculate_ltv(loan_amount, property_value):
    """
    Calculate the Loan-to-Value (LTV) ratio.

    Raises ValueError for invalid mortgage values.
    """

    # Validate the property value
    if property_value <= 0:
        raise ValueError("Property value must be greater than zero.")

    # Validate the loan amount
    if loan_amount < 0:
        raise ValueError("Loan amount cannot be negative.")

    # Calculate LTV
    ltv = (loan_amount / property_value) * 100

    return ltv


if __name__ == "__main__":

    # Example mortgage scenario
    loan_amount = 180000
    property_value = 200000

    # Calculate LTV
    result = calculate_ltv(loan_amount, property_value)

    # Display result
    print(f"Loan-to-Value Ratio: {result:.2f}%")