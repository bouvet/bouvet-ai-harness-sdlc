/**
 * Constants for AI Git Trailers Dashboard
 * 
 * Defines mappings for business value and problem complexity ratings.
 */

// Business value mappings (1-5 scale)
const BUSINESS_VALUE_LABELS = {
    1: "Very low",
    2: "Low",
    3: "Moderate",
    4: "High",
    5: "Very high"
};

// Problem complexity mappings (1-5 scale)
const PROBLEM_COMPLEXITY_LABELS = {
    1: "Trivial",
    2: "Easy",
    3: "Moderate",
    4: "Complex",
    5: "Very complex"
};

/**
 * Get the text label for a business value rating
 * @param {number|null} value - Business value rating (1-5) or null
 * @returns {string} Text label or '-' if value is null
 */
function getBusinessValueLabel(value) {
    if (value === null || value === undefined) {
        return "-";
    }
    return BUSINESS_VALUE_LABELS[value] || String(value);
}

/**
 * Get the text label for a problem complexity rating
 * @param {number|null} value - Problem complexity rating (1-5) or null
 * @returns {string} Text label or '-' if value is null
 */
function getProblemComplexityLabel(value) {
    if (value === null || value === undefined) {
        return "-";
    }
    return PROBLEM_COMPLEXITY_LABELS[value] || String(value);
}

/**
 * Get business value options for dropdown
 * @returns {Array} Array of {value, label} objects
 */
function getBusinessValueOptions() {
    return Object.entries(BUSINESS_VALUE_LABELS).map(([value, label]) => ({
        value: parseInt(value),
        label: label
    }));
}

/**
 * Get problem complexity options for dropdown
 * @returns {Array} Array of {value, label} objects
 */
function getProblemComplexityOptions() {
    return Object.entries(PROBLEM_COMPLEXITY_LABELS).map(([value, label]) => ({
        value: parseInt(value),
        label: label
    }));
}

/**
 * AI Contribution labels for slider display
 */
const AI_CONTRIBUTION_LABELS = {
    0: "None",
    0.25: "Minimal",
    0.5: "Partial",
    0.75: "Significant",
    1.0: "Full"
};

/**
 * AI Effectiveness labels for slider display
 */
const AI_EFFECTIVENESS_LABELS = {
    0: "Counterproductive",
    0.25: "Marginal",
    0.5: "Neutral",
    0.75: "Effective",
    1.0: "Highly effective"
};

/**
 * Get a descriptive label for AI contribution value
 * @param {number} value - Value between 0 and 1
 * @returns {string} Descriptive label
 */
function getAIContributionLabel(value) {
    if (value === null || value === undefined) return "Not set";
    // Find closest matching label
    const keys = Object.keys(AI_CONTRIBUTION_LABELS).map(Number).sort((a, b) => a - b);
    let closest = keys[0];
    for (const key of keys) {
        if (Math.abs(key - value) < Math.abs(closest - value)) {
            closest = key;
        }
    }
    return AI_CONTRIBUTION_LABELS[closest];
}

/**
 * Get a descriptive label for AI effectiveness value
 * @param {number} value - Value between 0 and 1
 * @returns {string} Descriptive label
 */
function getAIEffectivenessLabel(value) {
    if (value === null || value === undefined) return "Not set";
    // Find closest matching label
    const keys = Object.keys(AI_EFFECTIVENESS_LABELS).map(Number).sort((a, b) => a - b);
    let closest = keys[0];
    for (const key of keys) {
        if (Math.abs(key - value) < Math.abs(closest - value)) {
            closest = key;
        }
    }
    return AI_EFFECTIVENESS_LABELS[closest];
}
