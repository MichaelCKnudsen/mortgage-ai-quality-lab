def calculate_ltv(loan_amount, property_value):
    """
    Calculate the Loan-to-Value (LTV) ratio.
    """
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