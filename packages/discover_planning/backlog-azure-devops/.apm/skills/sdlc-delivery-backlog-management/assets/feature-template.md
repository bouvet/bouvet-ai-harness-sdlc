# Feature Template

Use this template when creating a Feature work item in Azure DevOps.

Map fields below to `wit_create_work_item` `fields` parameter.

## Fields

### Title
`System.Title`

> [Feature Title — what capability this delivers]

### Description
`System.Description`

> **What**
> [What the feature delivers — user-facing capability or technical enabler]
>
> **Why**
> [User impact, business value, or technical necessity]
>
> **Scope**
> [Boundaries — what is included and excluded]

### Acceptance Criteria
`Microsoft.VSTS.Common.AcceptanceCriteria`

Use Given/When/Then format or a checkbox list of verifiable criteria.

> **Given** [precondition]
> **When** [action]
> **Then** [expected result]
>
> - [ ] [Criterion 1 — specific, testable]
> - [ ] [Criterion 2 — specific, testable]

## Linking

A Feature must be a child of an Epic. Use `wit_work_items_link` with link type `System.LinkTypes.Hierarchy-Reverse` to set the parent Epic.

## Example `fields` payload

```json
{
  "System.Title": "Filter Todos by Status",
  "System.Description": "<h2>What</h2><p>Let users filter the todo list to show All, Active, or Completed todos.</p><h2>Why</h2><p>Users with long lists need to focus on what is left to do.</p><h2>Scope</h2><p>Covers the three status filters and keeping the selected filter in the URL. Custom filters deferred to next iteration.</p>",
  "Microsoft.VSTS.Common.AcceptanceCriteria": "<ul><li>Given a list with active and completed todos, When the user selects Active, Then only uncompleted todos are shown</li><li>Given the Completed filter is selected, When the user reloads the page, Then the Completed filter is still applied</li></ul>",
  "System.Tags": "",
  "System.AreaPath": ""
}
```
