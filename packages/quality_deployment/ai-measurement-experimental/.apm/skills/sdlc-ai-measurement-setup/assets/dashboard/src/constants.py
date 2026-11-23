"""Constants for AI Git Trailers Dashboard.

Defines mappings for business value and problem complexity ratings.
"""

# Business value mappings (1-5 scale)
BUSINESS_VALUE_LABELS = {
    1: "Very low",
    2: "Low",
    3: "Moderate",
    4: "High",
    5: "Very high",
}

# Problem complexity mappings (1-5 scale)
PROBLEM_COMPLEXITY_LABELS = {
    1: "Trivial",
    2: "Easy",
    3: "Moderate",
    4: "Complex",
    5: "Very complex",
}


def get_business_value_label(value: int | None) -> str:
    """Get the text label for a business value rating.
    
    Args:
        value: Business value rating (1-5) or None.
        
    Returns:
        Text label or '-' if value is None.
    """
    if value is None:
        return "-"
    return BUSINESS_VALUE_LABELS.get(value, str(value))


def get_problem_complexity_label(value: int | None) -> str:
    """Get the text label for a problem complexity rating.
    
    Args:
        value: Problem complexity rating (1-5) or None.
        
    Returns:
        Text label or '-' if value is None.
    """
    if value is None:
        return "-"
    return PROBLEM_COMPLEXITY_LABELS.get(value, str(value))
