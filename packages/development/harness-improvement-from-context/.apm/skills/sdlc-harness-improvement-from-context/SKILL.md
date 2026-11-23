---
name: sdlc-harness-improvement-from-context
description: "Analyze completed AI-assisted tasks to identify concrete improvements to skills, instructions, and agent definitions — then implement them. Examines the conversation history, context window usage, tool call patterns, and user feedback to find friction points and turn them into permanent harness upgrades. Use after a feature implementation, debugging session, or any multi-step task completes (successfully or not) and you want to distill lessons learned into harness enhancements. USE FOR: harness improvement, skill gap, improve instructions, retrospective, learning from context, what went wrong, lessons learned, compound improvements, context window analysis, token usage review, why did the AI struggle, teach the AI, post-task review, session debrief. DO NOT USE FOR: incident post-mortems for production outages (use sdlc-post-mortem), first-time setup of instruction files in a repository that has none."
---

# Harness Improvement from Context

Analyze completed tasks and the full conversation history to improve the AI harness — skills, instructions, and agent definitions. The goal is not just to fix what went wrong, but to make every future interaction better. Each improvement should compound: a pattern documented prevents ten future mistakes, a skill created saves hours across future sessions.

## When to Use This Skill

- **After multi-step tasks** — feature implementations, debugging sessions, refactoring work
- **After partial or failed tasks** — especially valuable when the AI struggled or the user had to re-steer
- **Periodically** — even successful tasks reveal optimization opportunities in how context was used
- **Skip for**: trivial one-shot questions, tasks where the AI performed as expected with no friction

## Improvement Workflow

1. **Conduct the post-implementation interview** — gather the user's perspective on what worked and what didn't (see interview section below).
2. **Analyze the conversation history** — examine tool calls, context consumption, rework patterns, and instruction effectiveness (see context window analysis below).
3. **Identify friction points** — where did the AI struggle, ask unnecessary questions, take wrong approaches, or produce suboptimal output?
4. **Map gaps to harness components** — which file(s) need updating? Is this a skill gap, an instruction gap, or an agent prompt issue?
5. **Apply the compound test** — for each proposed change, ask: "Does this fix only this instance, or does it prevent an entire category of similar issues?" Prefer changes that compound.
6. **Draft improvements** — create or update the relevant harness files. Present each change to an existing file as a concrete proposal before applying it:

   ```markdown
   - **File path:** {{TARGET_FILE}}
   - **Current text:** {{EXISTING_CONTENT — or "new section"}}
   - **Proposed text:** {{REPLACEMENT_CONTENT}}
   - **Rationale:** {{WHY_THIS_IMPROVES_OUTCOMES}}
   ```

   For a new skill, give the skill name, trigger description (when it should activate), purpose, and initial `SKILL.md` content.
7. **Validate** — confirm the changes address the identified gaps without adding unnecessary token cost, do not conflict with or duplicate existing instructions, skills, or agents, and do not break existing agent or skill behavior.

## Post-Implementation Interview

Before analyzing the conversation yourself, ask the user structured questions to surface friction that may not be visible in the transcript. Use the questions below as a guide — skip questions that don't apply, and adapt the tone to the task's complexity.

### Questions to ask

**Outcome quality**
- "Did the result match what you had in mind? What surprised you — positively or negatively?"
- "On a scale of 1-5, how much rework did you need to do after the AI finished?"

**Process friction**
- "Were there moments where you had to over-explain, re-steer, or correct the AI's approach?"
- "Did the AI go down a wrong path before finding the right one? What triggered the course correction?"

**Missing knowledge**
- "What did the AI not know that it should have? Project conventions, tech stack details, team preferences?"
- "Did it ask you questions that better instructions would have answered?"

**Taste and preferences**
- "Were there style or pattern choices the AI made that you'd want it to always do? Or never do?"
- "Did the AI's output match your team's conventions, or did you have to adjust it?"

**Tool and workflow**
- "Was the right agent or approach used? Should a different skill have been involved?"
- "Were there manual steps you had to do that could be automated in a skill?"

### When to interview vs. skip

| Task type | Interview depth |
|-----------|----------------|
| Multi-step feature implementation | Full interview — all question categories |
| Debugging / investigation session | Focus on missing knowledge and tool/workflow |
| Quick fix or small change | Skip interview — go straight to conversation analysis |
| Failed or abandoned task | Full interview — friction points are the primary value |

## Context Window Analysis

Examine the completed conversation to identify how context was used and where efficiency was lost. This analysis reveals systemic instruction and skill gaps that aren't visible from the output alone.

### Tool call audit

Review the tool calls made during the session and look for these patterns:

| Pattern | What it signals | Harness fix |
|---------|----------------|-------------|
| Same file read 3+ times | AI didn't retain key information, or instructions don't reference this file | Add file path and its role to `copilot-instructions.md` |
| 4+ searches for the same concept with different terms | Naming conventions or project structure aren't documented | Document naming conventions, add a glossary section |
| Sequential tool calls that could have been parallel | AI lacked confidence in what it was looking for | Clarify project structure in instructions so the AI can plan parallel reads |
| Searches that returned no useful results | AI guessed at names or locations | Document key directories, entry points, and file naming patterns |
| Repeated `ask_user` for information that exists in the codebase | Missing context in instructions | Add the missing facts to `copilot-instructions.md` or a scoped instruction file |
| Tool calls to explore before acting | AI lacked a mental model of the codebase | Add an architecture overview or "how things connect" section |

### Instruction effectiveness signals

Look for these patterns in the conversation flow:

- **Multiple attempts at the same step** — the AI tried an approach, it failed, and it had to backtrack. This often means instructions are ambiguous or missing for that scenario.
- **Unnecessary clarifying questions** — the AI asked the user something that well-written instructions would have answered. Each question consumed tokens and interrupted flow.
- **Wrong initial approach** — the AI started with an approach that didn't match project conventions (e.g., creating a new file when the pattern is to extend an existing one). This means conventions aren't documented.
- **Over-reading** — the AI read many files to understand context that a good instruction file would have summarized. Large context consumption early in a session is a signal that the instructions lack orientation material.

### Context cost awareness

When proposing additions to instruction files, weigh the token cost against the frequency of benefit:

- **High-frequency facts** (tech stack, build commands, test commands, directory structure) belong in `copilot-instructions.md` — they're loaded every session and save tokens overall by preventing exploration.
- **Medium-frequency facts** (specific conventions for a subsystem, integration patterns) belong in scoped `.instructions.md` files that load only when working in that area.
- **Low-frequency facts** (one-off workarounds, rarely-used APIs) belong in skills or reference docs that are loaded on demand — putting them in always-loaded instructions wastes tokens in most sessions.

Also check the reverse direction — **loaded vs. used**:

- Which always-loaded instructions, scoped instruction files, or skills were loaded but never referenced or applied in the session?
- Which facts in `copilot-instructions.md` (or `AGENTS.md`) are only relevant to one subsystem and could move to a scoped `.instructions.md` file with a narrow `applyTo` pattern?
- When proposing an addition to the always-loaded instructions, propose what can be trimmed or moved out to compensate.

## Review Checklist

### Skills Gaps

- [ ] Was there a repeatable task pattern that isn't covered by an existing skill?
- [ ] Did the AI lack a template or workflow that would have saved time?
- [ ] Was domain-specific knowledge needed that could be captured in a skill?
- [ ] Did the AI reinvent something that already exists but couldn't find it?

### Instruction Improvements

- [ ] Did the AI miss project conventions (naming, structure, patterns)?
- [ ] Were there build/test/deploy steps the AI didn't know about?
- [ ] Did the AI make assumptions that a clearer instruction file would prevent?
- [ ] Is `copilot-instructions.md` missing key tech stack details?
- [ ] Did the AI read many files just to orient itself — could an architecture summary help?

### Agent Prompt Refinements

- [ ] Did an agent produce output that was too generic or off-target?
- [ ] Was the wrong agent selected for the task?
- [ ] Does an agent's description need better trigger language?
- [ ] Should an agent's tool list be expanded or narrowed?

### Taste Extraction

- [ ] Did the user express preferences about code style, architecture, or naming during the session?
- [ ] Did the user correct the AI's output to match an undocumented convention?
- [ ] Are there implicit standards (error handling patterns, test structure, commit message style) that should be codified?
- [ ] Did the user's corrections reveal a pattern that applies beyond this single task?

## Improvement Report Template

```markdown
# Harness Improvement Report

**Date**: {{DATE}}
**Task reviewed**: {{TASK_DESCRIPTION}}
**Outcome**: {{SUCCESS | PARTIAL | FAILURE}}

## User Feedback Summary

{{Key points from the post-implementation interview. What worked, what didn't, what surprised the user.}}

## Context Window Analysis

| Metric | Value | Notes |
|--------|-------|-------|
| Tool calls (total) | {{COUNT}} | {{Breakdown: reads / searches / terminal / other}} |
| Redundant operations | {{COUNT}} | {{Files re-read, repeated searches, unnecessary exploration}} |
| User interruptions | {{COUNT}} | {{Times the user had to correct, re-steer, or clarify}} |
| Wrong approaches taken | {{COUNT}} | {{Times the AI started down the wrong path}} |
| Loaded but unused context | {{COUNT}} | {{Instructions, scoped files, or skills loaded but never applied}} |

## Friction Points Identified

1. {{FRICTION_POINT_1}}
2. {{FRICTION_POINT_2}}

## Proposed Changes

### Skills
| Action | Skill Name | What & Why | Compound Value |
|--------|-----------|------------|----------------|
| {{CREATE/UPDATE}} | {{SKILL_NAME}} | {{WHAT_AND_WHY}} | {{HOW_THIS_PREVENTS_FUTURE_SIMILAR_ISSUES}} |

### Instructions
| File | Change | Rationale | Compound Value |
|------|--------|-----------|----------------|
| {{FILE_PATH}} | {{CHANGE_DESCRIPTION}} | {{WHY_IT_HELPS}} | {{HOW_THIS_PREVENTS_FUTURE_SIMILAR_ISSUES}} |

### Agents
| Agent | Change | Rationale | Compound Value |
|-------|--------|-----------|----------------|
| {{AGENT_NAME}} | {{CHANGE_DESCRIPTION}} | {{WHY_IT_HELPS}} | {{HOW_THIS_PREVENTS_FUTURE_SIMILAR_ISSUES}} |

### Taste Codified
| Preference | Where to add | Example |
|-----------|-------------|---------|
| {{NAMING_STYLE / PATTERN / CONVENTION}} | {{copilot-instructions.md / skill / agent}} | {{CONCRETE_EXAMPLE_FROM_SESSION}} |

## Priority
- **High**: {{CHANGES_THAT_PREVENT_REPEATED_FAILURES}}
- **Medium**: {{CHANGES_THAT_IMPROVE_EFFICIENCY}}
- **Low**: {{NICE_TO_HAVE_REFINEMENTS}}
```

## Compound Engineering Principles

These principles guide which improvements are worth making and how to think about their value. Not every friction point deserves a harness change — the best changes are the ones that compound.

### The $100 Rule

When something fails that should have been prevented, treat it as if you fined yourself $100 — and spend that investment on the permanent fix. A test, a rule, a documented convention. The sting of the failure fuels the motivation to fix it forever.

### Fix it once, fix it forever

The question isn't "how do I fix this?" — it's "how do I fix this in a way that means the AI never makes this mistake again?" A one-off correction in a conversation is lost when the session ends. A correction codified in instructions, a skill, or an agent prompt persists across every future session.

### The compound test

For each proposed change, ask: "If the AI encounters 10 similar situations in the future, does this change help with all 10, or just this one?" If it only helps with this specific instance, it's probably not worth the token cost of adding to the harness. If it helps with all 10, it's a high-value investment.

### Extract taste, don't just enforce it

When the user corrects the AI's output, that correction reveals a preference — a piece of "taste" that currently lives only in the user's head. The goal is to move that taste into the harness so the AI shares it by default. Instead of the user correcting the same pattern repeatedly across sessions, document the preference once and let it apply everywhere.

## Guidelines

**DO**:
- Focus on systemic improvements, not one-off fixes — ask "would this also prevent the next 10 similar issues?"
- Include concrete examples of where the gap caused friction, pulled from the actual conversation
- Keep instruction additions concise — every token in `copilot-instructions.md` is loaded every session
- Check for existing skills before proposing new ones — extending is better than creating
- Weigh token cost against frequency: high-frequency knowledge in instructions, low-frequency in skills
- Extract the user's implicit preferences into codified conventions
- Preserve `{{PLACEHOLDER}}` tokens in templates and shared harness files — never replace them with project-specific values
- When adding to always-loaded instructions, remove or relocate something of similar size if possible

**DON'T**:
- Add rarely-used knowledge to `copilot-instructions.md` — use scoped `.instructions.md` or skills instead
- Create overlapping skills — merge or extend existing ones
- Add agent tools that aren't actually needed for the agent's role
- Add one-off patches that don't compound — if it only fixes this exact scenario, it's not worth the permanent token cost
- Skip the user interview for non-trivial tasks — the user's perspective reveals friction that transcript analysis misses
