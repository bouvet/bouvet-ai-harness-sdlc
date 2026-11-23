---
name: sdlc-architecture-decision-records
description: Draft, update, and review Architecture Decision Records (ADRs) using the repo template and conventions, and review code or design changes for conformance with accepted ADRs. Use when the user asks to create a new ADR, modify or supersede an existing ADR, review an ADR for completeness, or check whether a change follows established architectural decisions. Triggers on mentions of ADR, architecture decision, decision record, architectural choice, architecture review, or architectural conformance.
---

# Architecture Decision Record

Create and maintain ADRs in `{{DOCS_ROOT}}/architecture-decision-records/`.

## Output location

Resolve `{{DOCS_ROOT}}` from the `## Bouvet-AI-Harness config` section of `copilot-instructions.md` or `AGENTS.md` (line `` `{{DOCS_ROOT}}:<path>` ``, e.g. `` `{{DOCS_ROOT}}:docs` ``) before reading or creating files; trim any trailing slash. Never create a literal `{{DOCS_ROOT}}` folder. If that section or the docs root value is missing, ask the user for the root (default `docs`, e.g. `decisions`), add the section to `copilot-instructions.md` (or `AGENTS.md`), then proceed.

## Location and template

- **ADR directory**: `{{DOCS_ROOT}}/architecture-decision-records/`
- **Template**: `{{DOCS_ROOT}}/architecture-decision-records/adr-template.md`

## Required workflow

1. **Check existing decisions first.** Read the existing ADRs that touch the same concern before proposing anything. If an accepted ADR already covers it, update or supersede that ADR instead of creating a parallel one, and never silently contradict it. When the decision introduces a new dependency or technology, check the delivery tech radar (`sdlc-it-technology-lifecycle-status`) for its ring.
2. **Determine the next number.** Scan `{{DOCS_ROOT}}/architecture-decision-records/` for existing ADR files. Find the highest 4-digit number prefix, then add 1. Zero-pad to 4 digits (e.g., `0019` → `0020`).
3. **Create the file.** Name it `NNNN-title-in-kebab-case.md` in the ADR directory.
4. **Read the template.** Load `{{DOCS_ROOT}}/architecture-decision-records/adr-template.md` for the section structure.
5. **Fill in all sections** following the conventions below. Present real alternatives with their trade-offs in **Positions considered**.
6. **Include at least one mermaid diagram** where it adds clarity to the decision.
7. **When superseding**, set the old ADR's status to `Superseded.` and link both ADRs to each other under **Related Decisions**.

## Conformance review

Use this mode when asked to check code, a pull request, or a design against established architecture rather than write a new ADR.

1. Identify the architectural concern and the ADRs, tech radar entries, and integration register entries that govern it.
2. Compare the change against them and the patterns already used in the codebase.
3. Report using this structure:

```markdown
## Architecture conformance: {{CHANGE_OR_PR}}

**Conformance summary**: {{Conforms | Minor deviations | Violates accepted decisions}}

| # | Finding | Violated decision or pattern | Evidence | Recommendation |
|---|---------|------------------------------|----------|----------------|
| 1 | {{WHAT_DEVIATES}} | {{ADR NNNN or pattern name}} | {{file:line or link}} | {{FIX_OR_NEW_ADR}} |
```

Name the specific ADR or principle for every finding. If the deviation is intentional and justified, recommend a new or superseding ADR instead of forcing the change back.

## Conventions

These conventions override the template where they diverge:

### Frontmatter

```yaml
---
tags: [adr, <topic-tags>]
---
```

Always include `adr`. Add domain-relevant tags (e.g., `persistence`, `frontend`, `azure`).

### Title

```markdown
# NNNN - Descriptive Title
```

Use the 4-digit number, space-dash-space, then a concise title.

### Metadata fields

```markdown
**Date**: YYYY-MM-DD

**Status**: Accepted. | Pending. | Superseded.

**Deciders**: Full names of people involved
```

- Date in ISO 8601 format.
- Status with trailing period.
- Use **Deciders**

### Sections

Follow the template structure:

- **Decision** — State the architectural direction clearly.
- **Context**
  - **Issue** — What problem this addresses and why now.
  - **Assumptions** — Underlying assumptions (technology, cost, schedule).
  - **Constraints** — Environmental constraints the decision imposes.
- **Positions considered** — Viable alternatives evaluated.
- **Argument** — Why the chosen position was selected; include trade-offs.
- **Implications** — Consequences: new requirements, dependencies, follow-up decisions.
- **Related**
  - **Related Decisions** — Links to other ADRs.
  - **Related Artefacts** — Links to repos, docs, or diagrams.
- **Notes** — Additional context.

**Required sections**: Decision, Context/Issue, Positions considered, Argument. Omit other sections only when they genuinely do not apply — do not fill them with "N/A".

### Markdown

Use GitHub-flavored Markdown. Avoid MDX syntax.

## Mermaid diagrams

Include mermaid diagrams to visually underpin the decision. Choose the diagram type that best fits the decision's scope:

### Sequence diagrams

Use for decisions involving service interactions, API flows, or message-based communication.

````markdown
```mermaid
sequenceDiagram
    participant A as Service A
    participant B as Service B
    A->>B: Request
    B-->>A: Response
```
````

### C4 Context diagrams

Use for decisions about system boundaries, external actors, and high-level integration.

````markdown
```mermaid
C4Context
    title System Context
    Person(user, "User")
    System(sys, "Our System")
    System_Ext(ext, "External System")
    Rel(user, sys, "Uses")
    Rel(sys, ext, "Integrates with")
```
````

### C4 Container diagrams

Use for decisions about deployment topology, tech stacks, or component architecture.

````markdown
```mermaid
C4Container
    title Container Diagram
    Container(api, "API", "Python", "Handles requests")
    ContainerDb(db, "Database", "PostgreSQL", "Stores data")
    Rel(api, db, "Reads/Writes")
```
````

### Other useful types

- **Flowcharts**: For decision trees or process flows
- **Class diagrams**: For data model decisions
- **Deployment diagrams**: For infrastructure placement decisions

## Writing guidance

- Keep tone professional and concise
- Assume readers are already familiar with the existing technical solution and the business domain
- Prefer short sections with clear headings
- Record trade-offs and consequences explicitly
- Link to relevant issues, repos, or design docs when available

## Review checklist

Verify before finalizing an ADR:

- [ ] Existing ADRs were checked; the new ADR does not silently contradict or duplicate an accepted one
- [ ] Context and issue are clear and scoped
- [ ] Positions and rationale are explicit
- [ ] Decision states the chosen option and why
- [ ] Implications capture both positive and negative impacts
- [ ] At least one mermaid diagram is included where it adds value
- [ ] File is numbered correctly (highest existing + 1)
- [ ] Frontmatter includes `adr` tag plus relevant domain tags
- [ ] Date is ISO 8601, status has trailing period, field is "Deciders"
