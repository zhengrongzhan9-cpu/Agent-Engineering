
def calculator(a: float, b: float, operation: str):
    """Performs basic arithmetic calculations."""

    if operation == "add":
        return a + b

    elif operation == "subtract":
        return a - b

    elif operation == "multiply":
        return a * b

    elif operation == "divide":
        if b == 0:
            return "Error: Cannot divide by zero"
        return a / b

    else:
        return "Error: Invalid operation"


def company_lookup(company_name: str):
    """Looks up basic company information."""

    companies = {
        "nvidia": {
            "name": "NVIDIA",
            "industry": "Semiconductors",
            "ticker": "NVDA"
        },
        "apple": {
            "name": "Apple",
            "industry": "Consumer Electronics",
            "ticker": "AAPL"
        },
        "microsoft": {
            "name": "Microsoft",
            "industry": "Software",
            "ticker": "MSFT"
        }
    }

    company_name = company_name.strip().lower()

    if company_name in companies:
        return companies[company_name]

    return "Error: Company not found"


if __name__ == "__main__":
    print(calculator(123, 456, "multiply"))
    print(calculator(100, 0, "divide"))
    print(company_lookup("NVIDIA"))
    print(company_lookup("Unknown"))
