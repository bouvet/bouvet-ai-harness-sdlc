import * as core from "@actions/core";
import * as github from "@actions/github";

// Import helper functions and queries from separate modules
import {
  fetchPRDetailsAndLinkedIssues,
  fetchPRCommits,
  fetchProjectFieldValues,
  extractAllGitTrailers,
  aggregateLinkedIssues,
  parseTrailerSection,
  mergeTrailers,
  buildUpdatedBody,
  updatePRBody,
} from "./lib/helpers.js";

// =============================================================================
// CONSTANTS
// =============================================================================

const TRAILER_HEADER = `
> [!IMPORTANT]
> The section below is reserved for metadata related to AI assisted software development. 
> Some are detected automatically from commits in the pull request.
> Feature-business-value and Feature-problem-complexity will be pulled from linked issues to PR if available.
> AI-code-contribution and Feature-AI-effectiveness must be set by developer before squashing and merging.
> Do not add any text after the key value pairs
`;

// Must match TRAILER_HEADER above — update both together
const TRAILER_HEADER_PATTERN = />\s*\[!IMPORTANT\][^\r\n]*(?:\r?\n>[^\r\n]*)*/;

const TRAILER_KEYS = {
  AI_MODEL_USAGE: "AI-model-usage",
  AI_ASSIST_TOOL: "AI-assist-tool",
  AI_HARNESS_COMPONENT_USAGE: "AI-harness-component-usage",
  AI_CODE_CONTRIBUTION: "AI-code-contribution",
  FEATURE_AI_EFFECTIVENESS: "Feature-AI-effectiveness",
  FEATURE_BUSINESS_VALUE: "Feature-business-value",
  FEATURE_PROBLEM_COMPLEXITY: "Feature-problem-complexity",
};

const PROJECT_FIELD_NAMES = {
  FEATURE_BUSINESS_VALUE: "feature-business-value",
  FEATURE_PROBLEM_COMPLEXITY: "feature-problem-complexity",
};

// =============================================================================
// MAIN WORKFLOW
// =============================================================================

/**
 * Main entry point for the AI Trailers GitHub Action.
 *
 * Business Logic Flow:
 * 1. Fetch PR details and linked issues
 * 2. Fetch commits from PR
 * 3. Extract git trailers from commits
 * 4. Aggregate linked issues from all sources
 * 5. Fetch project field values from linked issues
 * 6. Parse existing trailers and merge with new data:
 *    - Multi-value trailers (AI-model-usage, etc.): Add new values, no duplicates
 *    - Manual trailers (AI-code-contribution, etc.): Only add if missing, never overwrite
 *    - Project field trailers: Update from linked issues if available
 * 7. Rebuild PR body with properly ordered trailers
 */
async function run() {
  const octokit = github.getOctokit(process.env.GITHUB_TOKEN);
  const log = { info: core.info, warn: core.warning, success: core.info };

  const context = {
    prNumber: process.env.PR_NUMBER,
    owner: github.context.repo.owner,
    repo: github.context.repo.repo,
  };

  log.info(`🚀 Starting AI Trailers action for PR #${context.prNumber} in ${context.owner}/${context.repo}`);

  // Step 1: Fetch PR details and linked issues
  const { pullRequest, linkedIssues } = await fetchPRDetailsAndLinkedIssues(octokit, log, context);
  let body = pullRequest.body || "";

  // Step 2: Fetch commits from PR
  const commits = await fetchPRCommits(octokit, log, context);

  // Step 3: Extract git trailers from commits
  const extractedTrailers = extractAllGitTrailers(commits, log, TRAILER_KEYS);

  // Step 4: Aggregate linked issues from all sources
  const linkedIssueNumbers = aggregateLinkedIssues(body, linkedIssues, log);

  // Step 5: Fetch project field values from linked issues
  log.info(`📊 Fetching project field values from linked issues...`);
  let projectFieldValues = { businessValue: null, problemComplexity: null };
  try {
    projectFieldValues = await fetchProjectFieldValues(octokit, log, context, linkedIssueNumbers, PROJECT_FIELD_NAMES);
    log.info(`   ${TRAILER_KEYS.FEATURE_BUSINESS_VALUE}: ${projectFieldValues.businessValue || "(not found in projects)"}`);
    log.info(`   ${TRAILER_KEYS.FEATURE_PROBLEM_COMPLEXITY}: ${projectFieldValues.problemComplexity || "(not found in projects)"}`);
  } catch (error) {
    log.warn(`⚠️ Could not fetch project field values: ${error.message}`);
    log.info(`   Continuing without project field values...`);
  }

  // Step 6: Parse existing trailer section and merge with new data
  log.info(`🔎 Processing trailers...`);
  
  const { trailerMap: existingTrailers, bodyBeforeTrailers } = parseTrailerSection(body, TRAILER_HEADER, TRAILER_HEADER_PATTERN, TRAILER_KEYS, log);
  
  // Merge all trailer data with proper strategies for each type
  const { mergedMap, changes } = mergeTrailers(
    existingTrailers,
    extractedTrailers,
    projectFieldValues,
    TRAILER_KEYS
  );
  
  // Log changes
  if (changes.added.length > 0) {
    log.info(`   ➕ Added: ${changes.added.join(', ')}`);
  }
  if (changes.updated.length > 0) {
    log.info(`   🔄 Updated: ${changes.updated.join(', ')}`);
  }
  if (changes.unchanged.length > 0) {
    log.info(`   ✓ Unchanged: ${changes.unchanged.join(', ')}`);
  }
  
  // Check if any changes were made
  const totalChanges = changes.added.length + changes.updated.length;
  if (totalChanges === 0) {
    log.success(`✅ All AI trailers already up to date in PR body`);
    return;
  }

  // Step 7: Build updated PR body and update
  const updatedBody = buildUpdatedBody(bodyBeforeTrailers, mergedMap, TRAILER_HEADER, TRAILER_KEYS);
  await updatePRBody(octokit, log, context, updatedBody);

  log.success(`🎉 Successfully updated AI trailers in PR #${context.prNumber} (${changes.added.length} added, ${changes.updated.length} updated)`);
}

run().catch((error) => {
  core.setFailed(error.message);
});