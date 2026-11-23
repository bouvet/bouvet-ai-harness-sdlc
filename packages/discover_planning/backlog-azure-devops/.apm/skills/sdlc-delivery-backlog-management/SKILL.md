---
name: sdlc-delivery-backlog-management
description: Create and manage backlog items (epics, features, user stories) with structured acceptance criteria and publish them to Azure DevOps via its MCP server. Use this skill whenever someone mentions creating a backlog item, adding an issue, writing a user story, drafting an epic, creating a task, filing a bug, adding to the backlog, creating a work item
---

# Delivery Backlog Management

Manage Azure DevOps backlog items for the consuming team via the Azure DevOps Remote MCP server.

## Configuration
Ask the user to define `Project`, `Team`, `DevOps Board`, and `DevOps Backlog`
before using this skill. Ask where these values should be persisted; recommend
the consumer repository's Copilot instructions file.


## Prerequisites

The `.vscode/mcp.json` must configure the `devops` server with toolsets `wit,work`:

```json
{
  "servers": {
    "devops": {
      "url": "https://mcp.dev.azure.com/<team>",
      "type": "http",
      "headers": {
        "X-MCP-Toolsets": "wit,work"
      }
    }
  }
}
```

**Before calling any MCP tool**, use `tool_search` with a description like `"Azure DevOps work items"` to load the deferred tools and inspect their exact parameter schemas. Do not guess parameter names.

> **Note:** Write tools use an action-based pattern (e.g. `mcp_devops_wit_work_item_write` with `action: "create"`). Read tools use individual names (e.g. `mcp_devops_wit_get_work_item`).

## Work Item Types

Only three work item types are used. **Do not** create Task or Bug items.

| Type | Template | Parent type |
|------|----------|-------------|
| Epic | [epic-template.md](assets/epic-template.md) | — |
| Feature | [feature-template.md](assets/feature-template.md) | Epic |
| User Story | [user-story-template.md](assets/user-story-template.md) | Feature |

**Hierarchy**: Epic → Feature → User Story (linked via `linkType: "parent"` on the child work item).

## Work Item URL Convention

When referencing any work item in output, include a direct browser link using this pattern https://dev.azure.com/<team>/<project>/_workitems/edit/{id}

## GitHub Artifact Links in Work Items

When fetching a work item with `expand: "relations"`, GitHub-linked PRs and commits appear as `ArtifactLink` relations using the `vstfs:///` URL scheme:

Always use the script [scripts/extract_github_links.py](scripts/extract_github_links.py) to extract GitHub PR and commit links from work item JSON (single or array). Do not attempt to make your own PowerShell script.

Pipe work item JSON via stdin (preferred) or pass a file path.

```bash
# Pipe JSON directly (preferred — no temp file needed)
echo '<work-item-json>' | python .agents/skills/sdlc-delivery-backlog-management/scripts/extract_github_links.py \
    --type PullRequest

# Or from a file for large batches
python .agents/skills/sdlc-delivery-backlog-management/scripts/extract_github_links.py \
    --gh-commands work-items.json
```

The paths above are for the Copilot target. For another target, run the same
script from that target's deployed `sdlc-delivery-backlog-management` skill directory.
### Read tools

| Tool | Key parameters | Purpose |
|------|---------------|---------|
| `mcp_devops_work_list_team_iterations` | `project`, `team`, `timeframe` | List iterations; use `timeframe: "current"` for active sprint. Returns iteration objects with `id` (GUID) and `path`. |
| `mcp_devops_wit_get_work_items_for_iteration` | `project`, `iterationId`, `team` | Get work items in an iteration. **`iterationId` is a GUID** from `work_list_team_iterations`, not the friendly path. |
| `mcp_devops_wit_get_work_item` | `id`, `project`, `expand`, `fields` | Get single work item. Use `expand: "relations"` to see parent/child links. **Note:** `expand` and `fields` are mutually exclusive — if you use `expand: "relations"`, do not pass `fields`. |
| `mcp_devops_wit_get_work_items_batch_by_ids` | `project`, `ids`, `fields` | Batch-fetch multiple work items by ID array. |
| `mcp_devops_wit_list_work_item_comments` | `project`, `workItemId` | List comments on a work item. |
| `mcp_devops_search_workitem` | `searchText`, `project`, `workItemType` | Full-text search for work items. Use to find Features by keyword. |
| `mcp_devops_wit_my_work_items` | `project` | List work items assigned to the current user. |

### Write tools

Write tools use an **action-based** pattern: a single tool name with an `action` parameter.

| Tool | Action | Key parameters | Purpose |
|------|--------|---------------|--------|
| `mcp_devops_wit_work_item_write` | `create` | `project`, `workItemType`, `fields` | Create a new work item. `fields` is an **array of objects** `[{name, value, format?}]` where `name` is the field reference name (e.g. `System.Title`), `value` is the field value, and `format` is optional (e.g. `"Markdown"`). |
| `mcp_devops_wit_work_item_write` | `update` | `id`, `updates` | Update fields on an existing work item. |
| `mcp_devops_wit_work_item_write` | `add_child` | `parentId`, `project`, `workItemType`, `items` | Create child work items under a parent in one call. |
| `mcp_devops_wit_work_item_comment_write` | `add` | `project`, `workItemId`, `comment` | Add a comment to a work item. |
| `mcp_devops_wit_work_item_link_write` | `link` | `id`, `linkToId`, `linkType`, `project` | Link work items together. Use `linkType: "parent"` to set a parent. |

---

## Workflow: Get Sprint Overview

Use when the user asks about the current sprint, iteration status, or wants an overview.

### Steps

1. **Get current iteration**

   Call `mcp_devops_work_list_team_iterations` with:
   - `project`: 
   - `team`: 
   - `timeframe`: `"current"`

   Extract the iteration `id` (GUID), `name`, `path`, and date range from the response.

2. **Get iteration work items**

   Call `mcp_devops_wit_get_work_items_for_iteration` with:
   - `project`: 
   - `iterationId`: the GUID from step 1
   - `team`: 

3. **Fetch full details**

   If the iteration response only returns IDs/summaries, call `mcp_devops_wit_get_work_items_batch_by_ids` with the work item IDs to get titles, states, assigned-to, tags, and types.

4. **Identify key items**

   - **Urgent items**: If the team marks urgent work with a tag or title prefix (for example `Expedite`), highlight these items prominently.

## Workflow: Add New User Story

Use when the user wants to create a new user story for the current sprint.

### Steps

1. **Get current iteration**

2. **Identify the parent Feature**

   User stories must be linked to a Feature. Strategies to find the right one (try in order):

   a. **From current iteration**: Look at existing User Stories in the iteration. Fetch one with `mcp_devops_wit_get_work_item` using `expand: "relations"` to find its parent Feature ID. If the new story is related to the same area, reuse that Feature.

   b. **Search by keyword**: Call `mcp_devops_search_workitem` with `workItemType: "Feature"`, `project: `, and relevant keywords from the user's request.

   Present the identified Feature(s) to the user and confirm which one to use.

3. **Read the template**

   Read [assets/user-story-template.md](assets/user-story-template.md) for the field structure.

4. **Draft the user story**

   Based on user input, fill in:
   - `System.Title` — "As a [persona], I want [goal] so that [benefit]"
   - `System.Description` — Context, Scope, Technical Notes (HTML format)
   - `Microsoft.VSTS.Common.AcceptanceCriteria` — Given/When/Then or checklist (HTML format)
   - `System.Tags` —  (plus any additional tags)
   - `System.IterationPath` — 
   - `System.AreaPath` — 

5. **Present and review — MANDATORY**

   **Stop and present the full draft to the user.** Ask these direct questions:
   - Is the title clear? Does it follow the "As a…I want…so that" format?
   - Is the description complete? Any missing context or scope?
   - Are the acceptance criteria specific and testable?
   - Is **[Feature Name]** the correct parent Feature?
   - Who should be assigned? (leave blank if unassigned)
   - Tags to add?

   **Do not call `mcp_devops_wit_work_item_write` until the user approves.**

6. **Create the work item**

   After approval, call `mcp_devops_wit_work_item_write` with:
   - `action`: `"create"`
   - `project`: 
   - `workItemType`: `"User Story"`
   - `fields`: array of `{name, value}` objects from step 4

7. **Link to parent Feature**

   Call `mcp_devops_wit_work_item_link_write` to create a parent link:
   - `action`: `"link"`
   - `id`: the newly created work item ID
   - `linkToId`: the parent Feature ID
   - `linkType`: `"parent"`
   - `project`: 

---

## Workflow: Update Existing User Story

Use when the user wants to modify an existing work item (comment, description, acceptance criteria, assignee, or state).

### Steps

1. **Fetch current state**

   Call `mcp_devops_wit_get_work_item` with the work item `id` and `project: ` to see current field values before making changes.

2. **Determine update type and apply**

   | Update type | Tool | Action | Details |
   |------------|------|--------|--------|
   | Add comment | `mcp_devops_wit_work_item_comment_write` | `add` | `project: `, `workItemId`, `comment` |
   | Update description | `mcp_devops_wit_work_item_write` | `update` | Update `System.Description` field |
   | Update acceptance criteria | `mcp_devops_wit_work_item_write` | `update` | Update `Microsoft.VSTS.Common.AcceptanceCriteria` field |
   | Change assignee | `mcp_devops_wit_work_item_write` | `update` | Update `System.AssignedTo` field |
   | Change state | `mcp_devops_wit_work_item_write` | `update` | Update `System.State` field (New, Active, Resolved, Closed) |

3. **Present changes before applying**

   Show the user what will change (old → new) and confirm before calling the update tool.

---

## Workflow: Review Sprint Goals

Use when the user asks about sprint goals or objectives.

### Steps

1. **Get current iteration work items** — Reuse steps 1–3 from Sprint Overview.

2. **Find the Sprint goals** - This is usually different in different deliveries.


3. **Present goals**

   Display the sprint goals in a clear, readable format.

4. **Assess progress**

   Compare goals against the state of other work items in the sprint:
   - How many items are completed vs. in-progress vs. not started?
   - Are there blocked items?
   - Are urgent items on track?
   - Is the sprint likely to meet its goals based on current progress?

---

## Workflow: Review and Summarize Completed Sprint

Use when the user wants a retrospective summary of a completed sprint.

### Steps

1. **Identify the sprint**

   Call `mcp_devops_work_list_team_iterations` with `project: `, `team: `. If the user doesn't specify which sprint, use the most recently completed iteration (the one just before the current iteration).

2. **Get all work items**

   Call `mcp_devops_wit_get_work_items_for_iteration` with the iteration GUID.

3. **Fetch full details**

   Call `mcp_devops_wit_get_work_items_batch_by_ids` for all work item IDs. Request fields: `System.Title`, `System.State`, `System.WorkItemType`, `System.AssignedTo`, `System.Tags`, `System.Description`, `Microsoft.VSTS.Common.AcceptanceCriteria`.

4. **Fetch individual items with relations**

   For each User Story, call `mcp_devops_wit_get_work_item` with `expand: "relations"` to find linked Pull Requests. PR links use artifact URI format containing the PR number.

5. **Fetch PR details via GH CLI**

   For each linked GitHub PR, run in terminal:
   ```
   gh pr view <pr-number> --repo <repo_org>/<repo> --json title,body,additions,deletions,changedFiles,reviews,state
   ```

## Workflow: Explore Epic Status

Use when the user asks about the status of an epic or wants a tree view of all work under an epic.

There is **no single tool** that returns the full hierarchy. You must walk the tree level by level using `wit_get_work_item` with `expand: "Relations"`.

### Steps

1. **Get the Epic with relations**

   Call `mcp_devops_wit_get_work_item` with:
   - `id`: the Epic ID 
   - `project`: 
   - `expand`: 

   In the response, filter the `relations` array for entries where `rel` is `"System.LinkTypes.Hierarchy-Forward"`. Each matching entry is a **child Feature**. Extract the work item ID from the `url` field (the last path segment).

2. **Get each Feature with relations**

   For each child Feature ID from step 1, call `mcp_devops_wit_get_work_item` with:
   - `id`: the Feature ID
   - `project`: 
   - `expand`: 

   This returns the Feature's fields (title, state) **and** its child User Stories (again via `System.LinkTypes.Hierarchy-Forward` relations).

   > **Tip**: These calls are independent and can be made in parallel.

3. **Batch-fetch User Story details**

   Collect all User Story IDs from step 2 and call `mcp_devops_wit_get_work_items_batch_by_ids` with:
   - `project`: 
   - `ids`: array of all User Story IDs

   This is more efficient than fetching each User Story individually.

## Creating Epics and Features

These are created less frequently. Follow the same draft → present → ask questions → create pattern.

### Epic

1. Read [assets/epic-template.md](assets/epic-template.md)
2. Draft fields: Title, Description (with Expected Outcome, Feature List, Stakeholders, References sections)
3. Present and confirm with user
4. Call `mcp_devops_wit_work_item_write` with `action: "create"`, `workItemType: "Epic"`
5. Epics are top-level; no parent link required unless nesting under a program-level epic

### Feature

1. Read [assets/feature-template.md](assets/feature-template.md)
2. Identify parent Epic
3. Draft fields: Title, Description, Acceptance Criteria
4. Present and confirm with user
5. Call `mcp_devops_wit_work_item_write` with `action: "create"`, `workItemType: "Feature"`
6. Link to parent Epic using `mcp_devops_wit_work_item_link_write` with `action: "link"`, `linkType: "parent"`
