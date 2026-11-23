# User Story Template

Use this template when creating a User Story work item in Azure DevOps.

Map fields below to `wit_create_work_item` `fields` parameter.

## Fields

### Title
`System.Title`

Format: `As a [persona], I want [goal] so that [benefit]`

> As a [todo user / developer / product owner], I want [specific goal] so that [measurable benefit]

### Description
`System.Description`

> **Context**
> [Background — why this story exists, what problem it solves]
>
> **Scope**
> [What is included in this story; call out anything explicitly excluded]
>
> **Technical Notes**
> [Implementation hints, API references, relevant architecture decisions]

### Acceptance Criteria
`Microsoft.VSTS.Common.AcceptanceCriteria`

Use Given/When/Then format or a checkbox list of verifiable criteria.

> **Given** [precondition]
> **When** [action]
> **Then** [expected result]
>
> - [ ] [Criterion 1 — specific, testable, unambiguous]
> - [ ] [Criterion 2 — specific, testable, unambiguous]

## Required metadata

| Field | Value |
|-------|-------|
| `System.Tags` |  |
| `System.IterationPath` | Set to the current iteration path |
| `System.AreaPath` |  |

## Linking

A User Story must be a child of a Feature. Use `wit_work_items_link` with link type `System.LinkTypes.Hierarchy-Reverse` to set the parent Feature.

## Example `fields` payload

```json
{
  "System.Title": "As a todo user, I want to clear all completed todos at once so that my list stays focused on what is left to do",
  "System.Description": "<h2>Context</h2><p>Completed todos can currently only be deleted one at a time.</p><h2>Scope</h2><p>Add a Clear completed button to the list footer that is shown only when at least one todo is completed.</p><h2>Technical Notes</h2><p>Reuse the existing delete endpoint in the Todo API. See ADR-0001 for the persistence approach.</p>",
  "Microsoft.VSTS.Common.AcceptanceCriteria": "<ul><li>Given at least one completed todo, When the list is shown, Then the Clear completed button is visible</li><li>Given completed and active todos, When the user clicks Clear completed, Then all completed todos are removed and active todos remain</li><li>Given no completed todos, When the list is shown, Then the Clear completed button is hidden</li></ul>",
  "System.Tags": "",
  "System.IterationPath": "",
  "System.AreaPath": ""
}
```
