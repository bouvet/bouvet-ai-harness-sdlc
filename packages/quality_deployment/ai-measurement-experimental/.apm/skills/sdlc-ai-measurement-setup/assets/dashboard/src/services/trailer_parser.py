"""Git trailer extraction and validation.

Parses git commit messages to extract AI-related trailers and validates their format.
"""

import re
from dataclasses import dataclass, field
from typing import Optional


# Trailer names as they appear in git commit messages
TRAILER_AI_MODEL_USAGE = "AI-model-usage"
TRAILER_AI_ASSIST_TOOL = "AI-assist-tool"
TRAILER_AI_HARNESS_COMPONENT = "AI-harness-component-usage"
TRAILER_AI_CODE_CONTRIBUTION = "AI-code-contribution"
TRAILER_FEATURE_AI_EFFECTIVENESS = "Feature-AI-effectiveness"
TRAILER_FEATURE_BUSINESS_VALUE = "Feature-business-value"
TRAILER_FEATURE_PROBLEM_COMPLEXITY = "Feature-problem-complexity"

# Multi-value trailers (can appear multiple times)
MULTI_VALUE_TRAILERS = {
    TRAILER_AI_MODEL_USAGE,
    TRAILER_AI_ASSIST_TOOL,
    TRAILER_AI_HARNESS_COMPONENT,
}

# Single-value trailers (should only appear once)
SINGLE_VALUE_TRAILERS = {
    TRAILER_AI_CODE_CONTRIBUTION,
    TRAILER_FEATURE_AI_EFFECTIVENESS,
    TRAILER_FEATURE_BUSINESS_VALUE,
    TRAILER_FEATURE_PROBLEM_COMPLEXITY,
}

ALL_TRAILERS = MULTI_VALUE_TRAILERS | SINGLE_VALUE_TRAILERS


@dataclass
class ParsedTrailers:
    """Parsed and validated trailer values from a commit message."""

    # Multi-value trailers (lists, can be empty)
    ai_model_usage: list[str] = field(default_factory=list)
    ai_assist_tool: list[str] = field(default_factory=list)
    ai_harness_component: list[str] = field(default_factory=list)

    # Single-value trailers (nullable)
    ai_code_contribution: Optional[float] = None
    feature_ai_effectiveness: Optional[float] = None
    feature_business_value: Optional[int] = None
    feature_problem_complexity: Optional[int] = None

    # Validation errors encountered
    validation_errors: list[str] = field(default_factory=list)

    def has_any_ai_trailer(self) -> bool:
        """Check if any AI-related trailer is present."""
        return bool(
            self.ai_model_usage
            or self.ai_assist_tool
            or self.ai_harness_component
            or self.ai_code_contribution is not None
            or self.feature_ai_effectiveness is not None
            or self.feature_business_value is not None
            or self.feature_problem_complexity is not None
        )

    def to_dict(self) -> dict:
        """Convert to dictionary for DataFrame row."""
        # Deduplicate lists while preserving order
        unique_models = list(dict.fromkeys(self.ai_model_usage)) if self.ai_model_usage else []
        unique_tools = list(dict.fromkeys(self.ai_assist_tool)) if self.ai_assist_tool else []
        unique_components = list(dict.fromkeys(self.ai_harness_component)) if self.ai_harness_component else []
        
        return {
            "ai_model_usage": unique_models if unique_models else None,
            "ai_assist_tool": unique_tools if unique_tools else None,
            "ai_harness_component": unique_components if unique_components else None,
            "ai_code_contribution": self.ai_code_contribution,
            "feature_ai_effectiveness": self.feature_ai_effectiveness,
            "feature_business_value": self.feature_business_value,
            "feature_problem_complexity": self.feature_problem_complexity,
        }


def validate_model_usage(value: str) -> tuple[bool, str]:
    """Validate AI-model-usage format: must contain '/'.

    Args:
        value: The trailer value to validate.

    Returns:
        Tuple of (is_valid, cleaned_value or error_message).
    """
    value = value.strip()
    if "/" not in value:
        return False, f"AI-model-usage must contain '/': '{value}'"
    return True, value


def validate_assist_tool(value: str) -> tuple[bool, str]:
    """Validate AI-assist-tool format: must be non-empty string.

    Args:
        value: The trailer value to validate.

    Returns:
        Tuple of (is_valid, cleaned_value or error_message).
    """
    value = value.strip()
    if not value:
        return False, "AI-assist-tool must be non-empty"
    return True, value


def validate_harness_component(value: str) -> tuple[bool, str]:
    """Validate AI-harness-component-usage format: must contain ':'.

    Args:
        value: The trailer value to validate.

    Returns:
        Tuple of (is_valid, cleaned_value or error_message).
    """
    value = value.strip()
    if ":" not in value:
        return False, f"AI-harness-component-usage must contain ':': '{value}'"
    return True, value


def validate_code_contribution(value: str) -> tuple[bool, float | str]:
    """Validate AI-code-contribution format: float in [0.0, 1.0].

    Args:
        value: The trailer value to validate.

    Returns:
        Tuple of (is_valid, parsed_value or error_message).
    """
    value = value.strip()
    try:
        num = float(value)
        if not (0.0 <= num <= 1.0):
            return False, f"AI-code-contribution must be in [0.0, 1.0]: '{value}'"
        return True, num
    except ValueError:
        return False, f"AI-code-contribution must be a number: '{value}'"


def validate_ai_effectiveness(value: str) -> tuple[bool, float | str]:
    """Validate Feature-AI-effectiveness format: float in [0.0, 1.0].

    Args:
        value: The trailer value to validate.

    Returns:
        Tuple of (is_valid, parsed_value or error_message).
    """
    value = value.strip()
    try:
        num = float(value)
        if not (0.0 <= num <= 1.0):
            return False, f"Feature-AI-effectiveness must be in [0.0, 1.0]: '{value}'"
        return True, num
    except ValueError:
        return False, f"Feature-AI-effectiveness must be a number: '{value}'"


def validate_business_value(value: str) -> tuple[bool, int | str]:
    """Validate Feature-business-value format: integer in [1, 5].

    Args:
        value: The trailer value to validate.

    Returns:
        Tuple of (is_valid, parsed_value or error_message).
    """
    value = value.strip()
    try:
        num = int(value)
        if not (1 <= num <= 5):
            return False, f"Feature-business-value must be in [1, 5]: '{value}'"
        return True, num
    except ValueError:
        return False, f"Feature-business-value must be an integer: '{value}'"


def validate_problem_complexity(value: str) -> tuple[bool, int | str]:
    """Validate Feature-problem-complexity format: integer in [1, 5].

    Args:
        value: The trailer value to validate.

    Returns:
        Tuple of (is_valid, parsed_value or error_message).
    """
    value = value.strip()
    try:
        num = int(value)
        if not (1 <= num <= 5):
            return False, f"Feature-problem-complexity must be in [1, 5]: '{value}'"
        return True, num
    except ValueError:
        return False, f"Feature-problem-complexity must be an integer: '{value}'"


# Map trailer names to their validation functions
VALIDATORS = {
    TRAILER_AI_MODEL_USAGE: validate_model_usage,
    TRAILER_AI_ASSIST_TOOL: validate_assist_tool,
    TRAILER_AI_HARNESS_COMPONENT: validate_harness_component,
    TRAILER_AI_CODE_CONTRIBUTION: validate_code_contribution,
    TRAILER_FEATURE_AI_EFFECTIVENESS: validate_ai_effectiveness,
    TRAILER_FEATURE_BUSINESS_VALUE: validate_business_value,
    TRAILER_FEATURE_PROBLEM_COMPLEXITY: validate_problem_complexity,
}


def parse_trailers_from_dict(trailers_dict: dict[str, list[str]]) -> ParsedTrailers:
    """Parse and validate AI-related trailers from a trailers dictionary.

    Args:
        trailers_dict: Dictionary mapping trailer names to list of values.
                      This is typically from GitPython's commit.trailers_dict.

    Returns:
        ParsedTrailers with validated values and any validation errors.
    """
    result = ParsedTrailers()

    # Process multi-value trailers
    for value in trailers_dict.get(TRAILER_AI_MODEL_USAGE, []):
        valid, parsed = validate_model_usage(value)
        if valid:
            result.ai_model_usage.append(parsed)
        else:
            result.validation_errors.append(parsed)

    for value in trailers_dict.get(TRAILER_AI_ASSIST_TOOL, []):
        valid, parsed = validate_assist_tool(value)
        if valid:
            result.ai_assist_tool.append(parsed)
        else:
            result.validation_errors.append(parsed)

    for value in trailers_dict.get(TRAILER_AI_HARNESS_COMPONENT, []):
        valid, parsed = validate_harness_component(value)
        if valid:
            result.ai_harness_component.append(parsed)
        else:
            result.validation_errors.append(parsed)

    # Process single-value trailers (take the last value if multiple)
    code_contrib_values = trailers_dict.get(TRAILER_AI_CODE_CONTRIBUTION, [])
    if code_contrib_values:
        if len(code_contrib_values) > 1:
            result.validation_errors.append(
                f"Multiple {TRAILER_AI_CODE_CONTRIBUTION} trailers found, using last value"
            )
        valid, parsed = validate_code_contribution(code_contrib_values[-1])
        if valid:
            result.ai_code_contribution = parsed
        else:
            result.validation_errors.append(parsed)

    effectiveness_values = trailers_dict.get(TRAILER_FEATURE_AI_EFFECTIVENESS, [])
    if effectiveness_values:
        if len(effectiveness_values) > 1:
            result.validation_errors.append(
                f"Multiple {TRAILER_FEATURE_AI_EFFECTIVENESS} trailers found, using last value"
            )
        valid, parsed = validate_ai_effectiveness(effectiveness_values[-1])
        if valid:
            result.feature_ai_effectiveness = parsed
        else:
            result.validation_errors.append(parsed)

    business_values = trailers_dict.get(TRAILER_FEATURE_BUSINESS_VALUE, [])
    if business_values:
        if len(business_values) > 1:
            result.validation_errors.append(
                f"Multiple {TRAILER_FEATURE_BUSINESS_VALUE} trailers found, using last value"
            )
        valid, parsed = validate_business_value(business_values[-1])
        if valid:
            result.feature_business_value = parsed
        else:
            result.validation_errors.append(parsed)

    complexity_values = trailers_dict.get(TRAILER_FEATURE_PROBLEM_COMPLEXITY, [])
    if complexity_values:
        if len(complexity_values) > 1:
            result.validation_errors.append(
                f"Multiple {TRAILER_FEATURE_PROBLEM_COMPLEXITY} trailers found, using last value"
            )
        valid, parsed = validate_problem_complexity(complexity_values[-1])
        if valid:
            result.feature_problem_complexity = parsed
        else:
            result.validation_errors.append(parsed)

    return result


def parse_trailers(commit_message: str) -> ParsedTrailers:
    """Parse and validate all AI-related trailers from a commit message.
    
    This function provides a fallback parser for non-standard trailer formats
    where trailers may not be at the very end or may have descriptive headers.
    It searches the entire commit message for trailer-like patterns.

    Args:
        commit_message: The full commit message.

    Returns:
        ParsedTrailers with validated values and any validation errors.
    """
    # Parse output into dict using regex to find trailer-like patterns
    trailers_dict: dict[str, list[str]] = {}
    trailer_pattern = re.compile(r'^([A-Za-z][A-Za-z0-9-]*)\s*:\s*(.+)$', re.MULTILINE)
    
    for match in trailer_pattern.finditer(commit_message):
        key = match.group(1).strip()
        value = match.group(2).strip()
        
        # Only collect known AI trailers
        if key in ALL_TRAILERS:
            if key not in trailers_dict:
                trailers_dict[key] = []
            trailers_dict[key].append(value)
    
    return parse_trailers_from_dict(trailers_dict)
