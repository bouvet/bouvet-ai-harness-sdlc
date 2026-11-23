# Epic Template

Use this template when creating an Epic work item in Azure DevOps.

Map fields below to `wit_create_work_item` `fields` parameter.

## Fields

### Title
`System.Title`

> [Epic Title — concise name for the strategic initiative]

### Description
`System.Description`

> **Business Context**
> [Why this epic exists — strategic driver, business problem, opportunity]
>
> **Scope**
> [What is in scope and what is explicitly out of scope]

### Expected Outcome
Include in `System.Description` under a separate heading.

> **Expected Outcome**
> - [Measurable outcome 1]
> - [Measurable outcome 2]
> - [Success criteria / KPIs]

### Feature List
Include in `System.Description` under a separate heading.

> **Planned Features**
> - [ ] Feature A — [brief description]
> - [ ] Feature B — [brief description]
> - [ ] Feature C — [brief description]

### Stakeholders
Include in `System.Description` under a separate heading.

> **Stakeholders**
> - [Name / Team — Role]
> - [Name / Team — Role]

### References
Include in `System.Description` under a separate heading.

> **References**
> - [Link to design doc / ADR / research paper]
> - [Link to related epic or initiative]

## Example `fields` payload

```json
{
  "System.Title": "Todo List Persistence and Sync",
  "System.Description": "<h2>Business Context</h2><p>Users lose their todos when they reload the page or switch devices, which undermines trust in the Todo app.</p><h2>Expected Outcome</h2><ul><li>Todos survive page reloads and browser restarts</li><li>Todos are available on all of a user's devices within 5 seconds of a change</li></ul><h2>Planned Features</h2><ul><li>Local storage persistence</li><li>Cross-device sync via the Todo API</li><li>Conflict resolution for concurrent edits</li></ul><h2>Stakeholders</h2><ul><li>Todo Product Team — Owner</li></ul><h2>References</h2><ul><li><a href='https://example.net/adr'>ADR-0010</a></li></ul>",
  "System.Tags": "",
  "System.AreaPath": ""
}
```
