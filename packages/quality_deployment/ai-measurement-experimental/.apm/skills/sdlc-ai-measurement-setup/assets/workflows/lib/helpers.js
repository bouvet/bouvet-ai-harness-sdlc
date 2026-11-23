import { PR_DETAILS_QUERY, PROJECT_FIELDS_QUERY } from "./graphql-queries.js";

// =============================================================================
// HELPER FUNCTIONS - Data Extraction
// =============================================================================

/**
 * Extract trailer values from commit messages for a specific trailer key.
 * @param {Array} commits - List of commits from the PR
 * @param {string} trailerKey - The trailer key to search for (e.g., "AI-model-usage")
 * @returns {string[]} Array of unique trailer values
 */
function extractTrailerValuesFromCommits(commits, trailerKey) {
  const values = new Set();
  const pattern = new RegExp(`^${trailerKey}:\\s*(.+)$`, "i");

  for (const commit of commits) {
    const message = commit.commit.message || "";
    for (const line of message.split("\n")) {
      const match = line.match(pattern);
      if (match) {
        values.add(match[1].trim());
      }
    }
  }

  return [...values];
}

/**
 * Extract linked issue numbers from PR body text.
 * Matches patterns like: #123, fixes #456, closes #789
 * @param {string} prBody - The PR body text
 * @returns {number[]} Array of unique issue numbers
 */
function extractLinkedIssueNumbersFromBody(prBody) {
  const issuePattern = /(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)?[:\s]*#(\d+)/gi;
  const matches = [...prBody.matchAll(issuePattern)];
  return [...new Set(matches.map((m) => parseInt(m[1])))];
}

/**
 * Extract linked issues from GraphQL PR result.
 * Combines issues from closingIssuesReferences and ConnectedEvent timeline items.
 * @param {object} prResult - GraphQL query result
 * @param {object} log - Logger instance
 * @returns {Array<{number: number, title: string}>} Array of linked issues
 */
function extractLinkedIssuesFromGraphQL(prResult, log) {
  const linkedIssues = [];
  const pullRequest = prResult?.repository?.pullRequest;

  // Method 1: closingIssuesReferences (issues linked with closing keywords)
  const closingRefs = pullRequest?.closingIssuesReferences?.nodes || [];
  if (closingRefs.length > 0) {
    log.info(`   closingIssuesReferences: ${closingRefs.length} issue(s)`);
    for (const issue of closingRefs) {
      log.info(`   - #${issue.number}: "${issue.title}"`);
      if (!linkedIssues.find((i) => i.number === issue.number)) {
        linkedIssues.push({ number: issue.number, title: issue.title });
      }
    }
  }

  // Method 2: ConnectedEvent timeline items (manually linked via sidebar)
  const timelineItems = pullRequest?.timelineItems?.nodes || [];
  const connectedEvents = timelineItems.filter(
    (item) => item.__typename === "ConnectedEvent" && item.subject?.number
  );
  if (connectedEvents.length > 0) {
    log.info(`   ConnectedEvent timeline: ${connectedEvents.length} issue(s)`);
    for (const item of connectedEvents) {
      log.info(`   - #${item.subject.number}: "${item.subject.title}"`);
      if (!linkedIssues.find((i) => i.number === item.subject.number)) {
        linkedIssues.push({
          number: item.subject.number,
          title: item.subject.title,
        });
      }
    }
  }

  if (linkedIssues.length === 0) {
    log.info(`   No linked issues found via GraphQL API`);
  }

  return linkedIssues;
}

/**
 * Extract project field values from GraphQL result for a single issue.
 * @param {object} result - GraphQL query result
 * @param {object} log - Logger instance
 * @param {object} projectFieldNames - Project field name constants
 * @returns {{businessValue: string|null, problemComplexity: string|null}}
 */
function extractProjectFieldsFromResult(result, log, projectFieldNames) {
  const fieldValues = { businessValue: null, problemComplexity: null };
  const projectItems = result?.repository?.issue?.projectItems?.nodes || [];

  for (const projectItem of projectItems) {
    log.info(`   Project: "${projectItem?.project?.title}"`);
    const fields = projectItem?.fieldValues?.nodes || [];

    for (const field of fields) {
      const fieldName = field?.field?.name;
      const value = field?.name || field?.number?.toString() || field?.text;

      if (fieldName && value) {
        log.info(`     - ${fieldName}: ${value}`);
      }

      const fieldNameLower = (fieldName || "").toLowerCase();
      if (fieldNameLower === projectFieldNames.FEATURE_BUSINESS_VALUE && value && !fieldValues.businessValue) {
        fieldValues.businessValue = value;
      }
      if (fieldNameLower === projectFieldNames.FEATURE_PROBLEM_COMPLEXITY && value && !fieldValues.problemComplexity) {
        fieldValues.problemComplexity = value;
      }
    }

    if (fieldValues.businessValue && fieldValues.problemComplexity) {
      break;
    }
  }

  return fieldValues;
}

// =============================================================================
// HELPER FUNCTIONS - Trailer Building
// =============================================================================

/**
 * Get the canonical order of trailer keys from TRAILER_KEYS constants.
 * @param {object} trailerKeys - Trailer key constants
 * @returns {string[]} Ordered array of trailer key strings
 */
function getTrailerKeyOrder(trailerKeys) {
  return [
    trailerKeys.AI_MODEL_USAGE,
    trailerKeys.AI_ASSIST_TOOL,
    trailerKeys.AI_HARNESS_COMPONENT_USAGE,
    trailerKeys.AI_CODE_CONTRIBUTION,
    trailerKeys.FEATURE_AI_EFFECTIVENESS,
    trailerKeys.FEATURE_BUSINESS_VALUE,
    trailerKeys.FEATURE_PROBLEM_COMPLEXITY,
  ];
}

/**
 * Get multi-value trailer keys (can have multiple values).
 * @param {object} trailerKeys - Trailer key constants
 * @returns {string[]} Array of multi-value trailer key strings
 */
function getMultiValueKeys(trailerKeys) {
  return [
    trailerKeys.AI_MODEL_USAGE,
    trailerKeys.AI_ASSIST_TOOL,
    trailerKeys.AI_HARNESS_COMPONENT_USAGE,
  ];
}

/**
 * Get manual trailer keys (should never be overwritten once set).
 * @param {object} trailerKeys - Trailer key constants
 * @returns {string[]} Array of manual trailer key strings
 */
function getManualKeys(trailerKeys) {
  return [
    trailerKeys.AI_CODE_CONTRIBUTION,
    trailerKeys.FEATURE_AI_EFFECTIVENESS,
  ];
}

/**
 * Get project field trailer keys (updated from linked issues).
 * @param {object} trailerKeys - Trailer key constants
 * @returns {string[]} Array of project field trailer key strings
 */
function getProjectFieldKeys(trailerKeys) {
  return [
    trailerKeys.FEATURE_BUSINESS_VALUE,
    trailerKeys.FEATURE_PROBLEM_COMPLEXITY,
  ];
}

/**
 * Get default placeholder values for trailers.
 * @param {object} trailerKeys - Trailer key constants
 * @returns {object} Map of trailer key to default value
 */
function getDefaultValues(trailerKeys) {
  return {
    [trailerKeys.AI_MODEL_USAGE]: "<none detected>",
    [trailerKeys.AI_ASSIST_TOOL]: "<none detected>",
    [trailerKeys.AI_HARNESS_COMPONENT_USAGE]: "<none detected>",
    [trailerKeys.AI_CODE_CONTRIBUTION]: "0.0-1.0",
    [trailerKeys.FEATURE_AI_EFFECTIVENESS]: "0.0-1.0",
    [trailerKeys.FEATURE_BUSINESS_VALUE]: "1-5",
    [trailerKeys.FEATURE_PROBLEM_COMPLEXITY]: "1-5",
  };
}

/**
 * Parse the trailer section from PR body into a structured map.
 * Uses a regex pattern to find the header, tolerant of whitespace variations.
 * @param {string} body - The PR body text
 * @param {string} trailerHeader - The header that marks the trailer section
 * @param {RegExp} trailerHeaderPattern - Regex pattern to find the header (tolerant of whitespace)
 * @param {object} trailerKeys - Trailer key constants
 * @param {object} [log] - Optional logger instance
 * @returns {{trailerMap: Map<string, string[]>, hasTrailerSection: boolean, bodyBeforeTrailers: string}}
 */
function parseTrailerSection(body, trailerHeader, trailerHeaderPattern, trailerKeys, log) {
  const trailerMap = new Map();
  const keyOrder = getTrailerKeyOrder(trailerKeys);
  keyOrder.forEach(key => trailerMap.set(key, []));
  
  // Use regex to find the AI metadata header, tolerant of whitespace/line-ending variations
  const match = body.match(trailerHeaderPattern);
  const hasTrailerSection = match !== null && /AI assisted/i.test(match[0]);
  
  if (log) {
    if (hasTrailerSection) {
      log.info(`   Found existing AI metadata header at index ${match.index}, reusing`);
    } else {
      log.info(`   No existing AI metadata header found, creating new`);
    }
  }
  
  if (!hasTrailerSection) {
    return { trailerMap, hasTrailerSection, bodyBeforeTrailers: body };
  }
  
  const headerIndex = match.index;
  const headerEnd = headerIndex + match[0].length;
  
  const bodyBeforeTrailers = body.substring(0, headerIndex).replace(/\n+$/, '');
  const trailerSection = body.substring(headerEnd);
  
  // Parse each line in the trailer section
  const lines = trailerSection.split('\n');
  for (const line of lines) {
    const colonIndex = line.indexOf(':');
    if (colonIndex === -1) continue;
    
    const key = line.substring(0, colonIndex).trim();
    const value = line.substring(colonIndex + 1).trim();
    
    if (keyOrder.includes(key) && value) {
      trailerMap.get(key).push(value);
    }
  }
  
  return { trailerMap, hasTrailerSection, bodyBeforeTrailers };
}

/**
 * Check if a value is a placeholder/default value.
 * @param {string} value - The value to check
 * @param {object} trailerKeys - Trailer key constants
 * @returns {boolean} True if it's a placeholder value
 */
function isPlaceholderValue(value, trailerKeys) {
  const defaultValues = getDefaultValues(trailerKeys);
  return Object.values(defaultValues).some(
    defaultVal => value.toLowerCase() === defaultVal.toLowerCase()
  );
}

/**
 * Merge new trailer data into existing trailer map.
 * Handles different merge strategies for different trailer types.
 * @param {Map<string, string[]>} existingMap - Existing trailers parsed from PR body
 * @param {object} extractedTrailers - Trailers extracted from commits {modelUsages, assistTools, componentUsages}
 * @param {object} projectFieldValues - Values from linked issues {businessValue, problemComplexity}
 * @param {object} trailerKeys - Trailer key constants
 * @returns {{mergedMap: Map<string, string[]>, changes: {added: string[], updated: string[], unchanged: string[]}}}
 */
function mergeTrailers(existingMap, extractedTrailers, projectFieldValues, trailerKeys) {
  const mergedMap = new Map();
  const changes = { added: [], updated: [], unchanged: [] };
  
  const keyOrder = getTrailerKeyOrder(trailerKeys);
  const multiValueKeys = getMultiValueKeys(trailerKeys);
  const manualKeys = getManualKeys(trailerKeys);
  const projectFieldKeysList = getProjectFieldKeys(trailerKeys);
  const defaultValues = getDefaultValues(trailerKeys);
  
  // Process each trailer key in order
  for (const key of keyOrder) {
    const existingValues = existingMap.get(key) || [];
    let newValues = [];
    
    if (multiValueKeys.includes(key)) {
      // Multi-value trailers: merge values, no duplicates
      const commitValues = getCommitValuesForKey(key, extractedTrailers, trailerKeys);
      newValues = mergeMultiValues(existingValues, commitValues, key, changes, defaultValues, trailerKeys);
    } else if (manualKeys.includes(key)) {
      // Manual trailers: keep existing or add default, never overwrite
      newValues = mergeManualValue(existingValues, key, changes, defaultValues);
    } else if (projectFieldKeysList.includes(key)) {
      // Project field trailers: update from issue if available, never reset to default
      const issueValue = getProjectFieldValue(key, projectFieldValues, trailerKeys);
      newValues = mergeProjectFieldValue(existingValues, issueValue, key, changes, defaultValues);
    }
    
    mergedMap.set(key, newValues);
  }
  
  return { mergedMap, changes };
}

/**
 * Get commit values for a specific trailer key.
 */
function getCommitValuesForKey(key, extractedTrailers, trailerKeys) {
  if (key === trailerKeys.AI_MODEL_USAGE) return extractedTrailers.modelUsages || [];
  if (key === trailerKeys.AI_ASSIST_TOOL) return extractedTrailers.assistTools || [];
  if (key === trailerKeys.AI_HARNESS_COMPONENT_USAGE) return extractedTrailers.componentUsages || [];
  return [];
}

/**
 * Get project field value for a specific trailer key.
 */
function getProjectFieldValue(key, projectFieldValues, trailerKeys) {
  if (key === trailerKeys.FEATURE_BUSINESS_VALUE) return projectFieldValues.businessValue;
  if (key === trailerKeys.FEATURE_PROBLEM_COMPLEXITY) return projectFieldValues.problemComplexity;
  return null;
}

/**
 * Merge multi-value trailers (AI-model-usage, AI-assist-tool, AI-harness-component-usage).
 * - Adds new values from commits that don't exist yet
 * - Removes "<none detected>" placeholder if real values are found
 * - No duplicates (case-insensitive)
 * @param {string[]} existingValues - Existing values from PR body
 * @param {string[]} commitValues - Values from commits
 * @param {string} key - The trailer key
 * @param {object} changes - Changes tracking object
 * @param {object} defaultValues - Default placeholder values
 * @param {object} trailerKeys - Trailer key constants
 * @returns {string[]} Merged values
 */
function mergeMultiValues(existingValues, commitValues, key, changes, defaultValues, trailerKeys) {
  // Filter out placeholder values from existing
  const realExisting = existingValues.filter(v => !isPlaceholderValue(v, trailerKeys));
  
  // Find new values from commits that don't exist (case-insensitive)
  const newFromCommits = commitValues.filter(commitVal => 
    !realExisting.some(existing => existing.toLowerCase() === commitVal.toLowerCase())
  );
  
  if (newFromCommits.length > 0) {
    changes.added.push(`${key}: ${newFromCommits.join(', ')}`);
  }
  
  // Combine existing real values with new values
  const combined = [...realExisting, ...newFromCommits];
  
  // If no values found
  if (combined.length === 0) {
    // For AI-harness-component-usage, skip adding placeholder (return empty array)
    if (key === trailerKeys.AI_HARNESS_COMPONENT_USAGE) {
      return [];
    }
    
    // For other multi-value keys, use default placeholder
    if (existingValues.length === 0) {
      changes.added.push(key);
    }
    return [defaultValues[key]];
  }
  
  if (newFromCommits.length === 0 && realExisting.length === existingValues.length) {
    changes.unchanged.push(key);
  }
  
  return combined;
}

/**
 * Merge manual trailers (AI-code-contribution, Feature-AI-effectiveness).
 * - Keep existing value (never overwrite)
 * - Add default if no value exists
 * @param {string[]} existingValues - Existing values from PR body
 * @param {string} key - The trailer key
 * @param {object} changes - Changes tracking object
 * @param {object} defaultValues - Default placeholder values
 * @returns {string[]} Merged values
 */
function mergeManualValue(existingValues, key, changes, defaultValues) {
  if (existingValues.length > 0) {
    changes.unchanged.push(key);
    return existingValues;
  }
  
  changes.added.push(key);
  return [defaultValues[key]];
}

/**
 * Merge project field trailers (Feature-business-value, Feature-problem-complexity).
 * - Update with issue value if available and different
 * - Keep existing value if no issue value
 * - Add default only if no existing value and no issue value
 * @param {string[]} existingValues - Existing values from PR body
 * @param {string|null} issueValue - Value from linked issue
 * @param {string} key - The trailer key
 * @param {object} changes - Changes tracking object
 * @param {object} defaultValues - Default placeholder values
 * @returns {string[]} Merged values
 */
function mergeProjectFieldValue(existingValues, issueValue, key, changes, defaultValues) {
  if (issueValue) {
    // We have a value from the linked issue
    const existingHasDifferentValue = existingValues.length > 0 && 
      !existingValues.some(v => v.toLowerCase() === issueValue.toLowerCase());
    
    if (existingHasDifferentValue) {
      changes.updated.push(`${key}: ${issueValue}`);
    } else if (existingValues.length === 0) {
      changes.added.push(key);
    } else {
      changes.unchanged.push(key);
    }
    
    return [issueValue];
  }
  
  // No issue value - keep existing or add placeholder
  if (existingValues.length > 0) {
    changes.unchanged.push(key);
    return existingValues;
  }
  
  changes.added.push(key);
  return [defaultValues[key]];
}

/**
 * Format the merged trailer map back into a string section.
 * @param {Map<string, string[]>} trailerMap - Merged trailer map
 * @param {object} trailerKeys - Trailer key constants
 * @returns {string} Formatted trailer section (without header)
 */
function formatTrailerLines(trailerMap, trailerKeys) {
  const lines = [];
  const keyOrder = getTrailerKeyOrder(trailerKeys);
  
  for (const key of keyOrder) {
    const values = trailerMap.get(key) || [];
    // Skip keys with no values (allows omitting trailers when nothing found)
    if (values.length === 0) continue;
    
    for (const value of values) {
      lines.push(`${key}: ${value}`);
    }
  }
  
  return lines.join('\n');
}

/**
 * Build the complete updated PR body with trailers.
 * @param {string} bodyBeforeTrailers - PR body content before the trailer section
 * @param {Map<string, string[]>} trailerMap - Merged trailer map
 * @param {string} trailerHeader - The header for the trailer section
 * @param {object} trailerKeys - Trailer key constants
 * @returns {string} Complete updated PR body
 */
function buildUpdatedBody(bodyBeforeTrailers, trailerMap, trailerHeader, trailerKeys) {
  let body = bodyBeforeTrailers;
  
  // Ensure proper spacing before trailer section
  if (body.length > 0) {
    body = body.replace(/\n+$/, '') + '\n\n';
  }
  
  // Add header and trailers
  body += trailerHeader + '\n';
  body += formatTrailerLines(trailerMap, trailerKeys);
  
  return body;
}

// =============================================================================
// HELPER FUNCTIONS - GitHub API Operations
// =============================================================================

/**
 * Fetch PR details and linked issues using GraphQL with REST fallback.
 * @param {object} tools - Toolkit instance
 * @param {object} context - Repository context {owner, repo, prNumber}
 * @returns {Promise<{pullRequest: object, linkedIssues: Array}>}
 */
async function fetchPRDetailsAndLinkedIssues(octokit, log, context) {
  const { owner, repo, prNumber } = context;
  let linkedIssues = [];

  log.info(`📥 Fetching PR #${prNumber} details and linked issues...`);

  try {
    const prResult = await octokit.graphql(PR_DETAILS_QUERY, {
      owner,
      repo,
      prNumber: parseInt(prNumber),
    });

    linkedIssues = extractLinkedIssuesFromGraphQL(prResult, log);

    const pullRequest = prResult?.repository?.pullRequest;
    log.success(`✅ PR details fetched: "${pullRequest.title}"`);

    return { pullRequest, linkedIssues };
  } catch (error) {
    log.warn(`⚠️ GraphQL query failed: ${error.message}`);
    log.info(`   Falling back to REST API...`);

    const { data: prData } = await octokit.rest.pulls.get({
      owner,
      repo,
      pull_number: parseInt(prNumber),
    });

    log.success(`✅ PR details fetched: "${prData.title}"`);

    return {
      pullRequest: { title: prData.title, body: prData.body },
      linkedIssues: [],
    };
  }
}

/**
 * Fetch commits from the pull request.
 * @param {object} tools - Toolkit instance
 * @param {object} context - Repository context {owner, repo, prNumber}
 * @returns {Promise<Array>} Array of commits
 */
async function fetchPRCommits(octokit, log, context) {
  const { owner, repo, prNumber } = context;

  log.info(`📥 Fetching commits from PR #${prNumber}...`);

  const { data: commits } = await octokit.rest.pulls.listCommits({
    owner,
    repo,
    pull_number: parseInt(prNumber),
  });

  log.success(`✅ Found ${commits.length} commit(s) in PR`);

  return commits;
}

/**
 * Fetch project field values for linked issues.
 * @param {object} tools - Toolkit instance
 * @param {object} context - Repository context {owner, repo}
 * @param {number[]} issueNumbers - Array of issue numbers to check
 * @param {object} projectFieldNames - Project field name constants
 * @returns {Promise<{businessValue: string|null, problemComplexity: string|null}>}
 */
async function fetchProjectFieldValues(octokit, log, context, issueNumbers, projectFieldNames) {
  const { owner, repo } = context;
  const fieldValues = { businessValue: null, problemComplexity: null };

  if (issueNumbers.length === 0) {
    return fieldValues;
  }

  for (const issueNumber of issueNumbers) {
    try {
      log.info(`   Querying project fields for issue #${issueNumber}...`);
      log.info(`   Repository: ${owner}/${repo}`);

      const result = await octokit.graphql(PROJECT_FIELDS_QUERY, {
        owner,
        repo,
        issueNumber,
      });

      const projectItems = result?.repository?.issue?.projectItems?.nodes || [];
      log.info(`   Issue #${issueNumber} is in ${projectItems.length} project(s)`);

      const extracted = extractProjectFieldsFromResult(result, log, projectFieldNames);

      if (extracted.businessValue && !fieldValues.businessValue) {
        fieldValues.businessValue = extracted.businessValue;
      }
      if (extracted.problemComplexity && !fieldValues.problemComplexity) {
        fieldValues.problemComplexity = extracted.problemComplexity;
      }

      if (fieldValues.businessValue && fieldValues.problemComplexity) {
        break;
      }
    } catch (error) {
      logProjectFieldError(log, issueNumber, error);
    }
  }

  return fieldValues;
}

/**
 * Log detailed error information for project field fetch failures.
 * @param {object} log - Logger instance
 * @param {number} issueNumber - Issue number that failed
 * @param {Error} error - The error that occurred
 */
function logProjectFieldError(log, issueNumber, error) {
  log.warn(`   Failed to fetch project fields for issue #${issueNumber}: ${error.message}`);

  if (error.status) {
    log.warn(`   HTTP Status: ${error.status}`);
  }
  if (error.errors) {
    log.warn(`   GraphQL Errors: ${JSON.stringify(error.errors)}`);
  }
  if (error.request) {
    log.warn(`   Request URL: ${error.request?.url || "N/A"}`);
  }
  if (error.message.includes("Could not resolve to an Issue")) {
    log.warn(`   ⚠️ This may be a token permission issue. Ensure the token has 'repo' scope.`);
    log.warn(`   ⚠️ If running locally, try running in GitHub Actions instead.`);
  }
}

/**
 * Update the PR body with new content.
 * @param {object} tools - Toolkit instance
 * @param {object} context - Repository context {owner, repo, prNumber}
 * @param {string} body - New PR body content
 */
async function updatePRBody(octokit, log, context, body) {
  const { owner, repo, prNumber } = context;

  log.info(`💾 Updating PR body...`);

  await octokit.rest.issues.update({
    owner,
    repo,
    issue_number: parseInt(prNumber),
    body,
  });
}

// =============================================================================
// HELPER FUNCTIONS - Aggregation & Logging
// =============================================================================

/**
 * Extract all git trailers from commits and log results.
 * @param {Array} commits - Array of commits
 * @param {object} log - Logger instance
 * @param {object} trailerKeys - Trailer key constants
 * @returns {object} Object containing arrays of extracted trailer values
 */
function extractAllGitTrailers(commits, log, trailerKeys) {
  log.info(`🔍 Extracting git trailers from commit messages...`);

  const modelUsages = extractTrailerValuesFromCommits(commits, trailerKeys.AI_MODEL_USAGE);
  const assistTools = extractTrailerValuesFromCommits(commits, trailerKeys.AI_ASSIST_TOOL);
  const componentUsages = extractTrailerValuesFromCommits(commits, trailerKeys.AI_HARNESS_COMPONENT_USAGE);

  log.info(`   ${trailerKeys.AI_MODEL_USAGE}: ${modelUsages.length > 0 ? modelUsages.join(", ") : "(none found)"}`);
  log.info(`   ${trailerKeys.AI_ASSIST_TOOL}: ${assistTools.length > 0 ? assistTools.join(", ") : "(none found)"}`);
  log.info(`   ${trailerKeys.AI_HARNESS_COMPONENT_USAGE}: ${componentUsages.length > 0 ? componentUsages.join(", ") : "(none found)"}`);

  return { modelUsages, assistTools, componentUsages };
}

/**
 * Aggregate all linked issue numbers from multiple sources.
 * @param {string} prBody - PR body text
 * @param {Array} linkedIssuesFromGraphQL - Issues found via GraphQL
 * @param {object} log - Logger instance
 * @returns {number[]} Deduplicated array of issue numbers
 */
function aggregateLinkedIssues(prBody, linkedIssuesFromGraphQL, log) {
  log.info(`🔗 Searching for linked issues...`);

  const issuesFromBody = extractLinkedIssueNumbersFromBody(prBody);
  if (issuesFromBody.length > 0) {
    log.info(`   Found in PR body: ${issuesFromBody.map((n) => `#${n}`).join(", ")}`);
  }

  const issuesFromGraphQL = linkedIssuesFromGraphQL.map((issue) => issue.number);
  if (issuesFromGraphQL.length > 0) {
    log.info(`   Found via GraphQL: ${issuesFromGraphQL.map((n) => `#${n}`).join(", ")}`);
  }

  const allIssues = [...new Set([...issuesFromBody, ...issuesFromGraphQL])];

  if (allIssues.length > 0) {
    log.info(`   Total linked issues: ${allIssues.map((n) => `#${n}`).join(", ")}`);
  } else {
    log.info(`   No linked issues found`);
    log.info(`   ℹ️  Tip: Add "closes #N" to PR body, or link via Development section in sidebar`);
  }

  return allIssues;
}

export {
  // Data extraction
  extractTrailerValuesFromCommits,
  extractLinkedIssueNumbersFromBody,
  extractLinkedIssuesFromGraphQL,
  extractProjectFieldsFromResult,
  
  // Trailer configuration helpers
  getTrailerKeyOrder,
  getMultiValueKeys,
  getManualKeys,
  getProjectFieldKeys,
  getDefaultValues,
  
  // Trailer management
  parseTrailerSection,
  mergeTrailers,
  formatTrailerLines,
  buildUpdatedBody,
  
  // GitHub API operations
  fetchPRDetailsAndLinkedIssues,
  fetchPRCommits,
  fetchProjectFieldValues,
  logProjectFieldError,
  updatePRBody,
  
  // Aggregation & logging
  extractAllGitTrailers,
  aggregateLinkedIssues,
};