---
name: sdlc-threat-modelling
description: "Guide a team through structured threat modelling using STRIDE and OWASP Threat Dragon — identifying threats, mapping data flows, defining trust boundaries, and proposing mitigations stored as machine-readable models alongside source code. Use this skill whenever someone mentions threat model, STRIDE, attack surface, security design review, data flow diagram, DFD, trust boundary, Threat Dragon, security analysis, threat assessment, attack scenario, or security architecture review. Also use it when a user asks to review a feature for security risks, wants to document threats for a new component, or says things like 'what could go wrong with this design', 'map the attack surface', or 'we need a security review before launch'."
---

# Threat Modelling

Guide a team through structured threat modelling using the STRIDE framework and OWASP Threat Dragon. This skill covers identifying what can go wrong, where the attack surfaces are, how to mitigate risks, and how to store threat models as living, machine-readable documents in your repository.

## You Are the Threat Modeler — Not AI

The whole point of threat modelling is your team thinking through the system together. The people who designed it, built it, and operate it are the ones who understand the context, the shortcuts, the assumptions, and the dark corners where risks hide. AI didn't build your system and will confidently miss what matters.

Use AI as a complement to your thinking, not a replacement for it:

- **Reviewer** — After your team creates a threat model, ask AI to challenge it. "What did we miss?" or "What attack scenarios aren't covered?" works well because AI can pattern-match against known threat categories and point out gaps in your coverage.
- **Sparring partner** — Discuss specific attack scenarios and mitigations. "Could an attacker exploit this data flow?" or "Is rate limiting sufficient here?" gives you a second perspective to pressure-test your reasoning.
- **Guide** — Ask AI to explain unfamiliar concepts, attack patterns, or security controls. "What is a confused deputy attack?" or "How does CSRF work in this architecture?" builds the team's security literacy without derailing the session.

The threat model itself — the scoping, the architecture mapping, the threat identification, the risk judgment calls — should come from the people in the room.

## Workflow

1. **Define scope** — identify the system, feature, or component being modelled. Classify the data being processed (public, internal, confidential, restricted) because data sensitivity directly determines impact ratings. Note any compliance requirements (GDPR, HIPAA, PCI DSS) — these constrain which threats you can accept and which mitigations are mandatory.
2. **Review existing ADRs** — read through Architecture Decision Records for the system before mapping threats. ADRs capture the rationale behind earlier design choices — technology selections, authentication mechanisms, integration patterns, data storage decisions — that directly shape the threat surface. Some decisions may have been sound when made but deserve re-evaluation in light of new threats, changed requirements, or lessons learned since. Understanding *why* the architecture looks the way it does prevents the team from re-litigating settled questions and helps focus on decisions that may need revisiting.
3. **Map the architecture** — draw data flow diagrams in Threat Dragon showing components, data flows, and trust boundaries. Pay particular attention to third-party dependencies and external integrations — supply chain attacks exploit trust in components you don't control.
4. **Apply STRIDE** — systematically identify threats for each element in the diagram
5. **Rate risks** — assess likelihood and impact using the risk matrix below
6. **Define mitigations** — propose controls for each identified threat
7. **Store as code** — save the Threat Dragon JSON file in your repository alongside the source code
8. **Review with AI** — ask AI to challenge the completed model and surface blind spots. Validate every AI suggestion with the team before acting on it — AI may flag threats that don't apply to your context, and adding controls for irrelevant threats wastes effort and can introduce unnecessary complexity.

## STRIDE Categories

| Category | Question | Example Threats |
|----------|----------|-----------------|
| **S — Spoofing** | Can an attacker pretend to be someone else? | Stolen credentials, forged tokens, session hijacking |
| **T — Tampering** | Can data be modified without detection? | SQL injection, man-in-the-middle, unsigned payloads |
| **R — Repudiation** | Can a user deny performing an action? | Missing audit logs, unsigned transactions |
| **I — Information Disclosure** | Can sensitive data be exposed? | Verbose errors, unencrypted storage, log leakage |
| **D — Denial of Service** | Can the system be made unavailable? | Resource exhaustion, unbounded queries, amplification attacks |
| **E — Elevation of Privilege** | Can a user gain unauthorized access? | Broken access control, privilege escalation, insecure defaults |

### Which STRIDE categories apply to which DFD elements

Not every STRIDE category applies to every element type. Use this mapping to focus your analysis:

| Element Type | Applicable STRIDE Categories |
|-------------|------------------------------|
| External Entity | Spoofing, Repudiation |
| Process | Spoofing, Tampering, Repudiation, Information Disclosure, DoS, Elevation of Privilege |
| Data Store | Tampering, Information Disclosure, DoS |
| Data Flow | Tampering, Information Disclosure, DoS |

## OWASP Threat Dragon

[Threat Dragon](https://owasp.org/www-project-threat-dragon/) is a free, open-source threat modelling tool from OWASP. It produces machine-readable JSON output by default, which means your threat models can live in version control, be diffed in pull requests, and be read by AI tools in context.

### Why Threat Dragon

Most threat models end up as static wiki pages or slide decks that nobody updates. Threat Dragon solves this by storing models as structured JSON — a format that travels with your code, shows up in diffs, and gives AI reviewers something concrete to work with. When you commit a threat model file alongside your source code, anyone reviewing a PR can see both the code change and its security implications.

### Quick start with Docker (local development only)

This command is for local exploration and development. The secrets are passed as environment variables, which are visible via `docker inspect` — do not use this approach in shared or production environments.

```bash
docker run -p 3000:3000 \
  -e ENCRYPTION_JWT_SIGNING_KEY=$(openssl rand -hex 32) \
  -e ENCRYPTION_JWT_REFRESH_SIGNING_KEY=$(openssl rand -hex 32) \
  -e ENCRYPTION_KEYS='[{"isPrimary":true,"id":0,"value":"'$(openssl rand -hex 16)'"}]' \
  -e NODE_ENV=production \
  owasp/threat-dragon:stable
```

Then open `http://localhost:3000` in your browser. Desktop installers for Windows, macOS, and Linux are also available from the [releases page](https://github.com/OWASP/threat-dragon/releases).

### Threat Dragon file format

Threat Dragon saves models as JSON. Store these files in your repository (e.g., `docs/threat-models/checkout-flow.json`) so they evolve with your system:

```json
{
  "version": "2.2.0",
  "summary": {
    "title": "{{FEATURE_OR_SYSTEM_NAME}}",
    "owner": "{{TEAM_NAME}}",
    "description": "Threat model for {{DESCRIPTION}}"
  },
  "detail": {
    "contributors": [
      {"name": "{{CONTRIBUTOR}}"}
    ],
    "diagrams": [
      {
        "id": 0,
        "title": "{{DIAGRAM_TITLE}}",
        "diagramType": "STRIDE",
        "cells": []
      }
    ]
  }
}
```

The `cells` array contains all DFD elements (processes, data stores, external entities, data flows, trust boundaries) and their associated threats. Threat Dragon populates this as you build the diagram.

### Recommended repository layout

```
docs/
  threat-models/
    checkout-flow.json       # Threat Dragon model file
    checkout-flow-report.md  # Human-readable summary (optional)
```

Keep the JSON file as the source of truth. Generate markdown reports from Threat Dragon for stakeholders who prefer reading prose.

**Access control consideration:** Threat model files describe known weaknesses, unmitigated risks, and potential attack paths. If your repository is public or broadly accessible, consider whether the threat model reveals information an attacker could exploit. For sensitive systems, store threat models in a private repository or a restricted directory with appropriate access controls.

## Threat Model Report Template

For teams that also want a human-readable document (for design reviews, compliance, or stakeholders without Threat Dragon access), use this template. The Threat Dragon JSON file remains the authoritative machine-readable version.

```markdown
# Threat Model: {{FEATURE_OR_SYSTEM_NAME}}

**Date**: {{DATE}}
**Author**: {{AUTHOR}}
**Version**: {{VERSION}}
**Status**: {{Draft|In Review|Approved}}

## 1. Scope

**What is being modelled**: {{DESCRIPTION}}
**In scope**: {{COMPONENTS, APIs, DATA FLOWS}}
**Out of scope**: {{WHAT IS EXCLUDED AND WHY}}
**Data classification**: {{PUBLIC, INTERNAL, CONFIDENTIAL, RESTRICTED}}
**Compliance requirements**: {{GDPR, HIPAA, PCI DSS, SOC 2, NONE}}

## 2. Architecture Overview

**Components**:
- {{Component A}} — {{purpose}}
- {{Component B}} — {{purpose}}
- {{External Service}} — {{purpose}}

**Data flows**:
1. {{User}} → {{API Gateway}} → {{Backend Service}} → {{Database}}
2. {{Backend Service}} → {{External API}}

**Trust boundaries**:
- [ ] Internet ↔ API Gateway (public boundary)
- [ ] API Gateway ↔ Internal services (network boundary)
- [ ] Application ↔ Database (data boundary)
- [ ] Service ↔ External third-party API (organizational boundary)

## 3. Assets

| Asset | Sensitivity | Location |
|-------|-------------|----------|
| {{User credentials}} | High | {{Auth service, database}} |
| {{Personal data}} | High | {{Database, API responses}} |
| {{Session tokens}} | High | {{Browser, API gateway}} |
| {{Application logs}} | Medium | {{Log aggregator}} |

## 4. Threats

| ID | STRIDE | Threat | Component | Likelihood | Impact | Risk |
|----|--------|--------|-----------|------------|--------|------|
| T1 | Spoofing | {{Threat description}} | {{Component}} | {{H/M/L}} | {{H/M/L}} | {{Critical/High/Med/Low}} |
| T2 | Tampering | {{Threat description}} | {{Component}} | {{H/M/L}} | {{H/M/L}} | {{Critical/High/Med/Low}} |

## 5. Mitigations

| Threat ID | Mitigation | Status | Owner |
|-----------|------------|--------|-------|
| T1 | {{Control or countermeasure}} | {{Planned/Implemented/Accepted}} | {{OWNER}} |
| T2 | {{Control or countermeasure}} | {{Planned/Implemented/Accepted}} | {{OWNER}} |

## 6. Accepted Risks

| Threat ID | Justification | Accepted By | Date |
|-----------|---------------|-------------|------|
| {{ID}} | {{Why this risk is accepted}} | {{NAME}} | {{DATE}} |
```

## Risk Rating Matrix

Rate each threat by **Likelihood** × **Impact**:

|  | **Low Impact** | **Medium Impact** | **High Impact** |
|--|----------------|-------------------|-----------------|
| **High Likelihood** | Medium | High | Critical |
| **Medium Likelihood** | Low | Medium | High |
| **Low Likelihood** | Low | Low | Medium |

**Likelihood factors**: attack complexity, attacker motivation, exposure, existing controls
**Impact factors**: data sensitivity, user count, regulatory implications, business disruption

## Common Mitigations by Category

| STRIDE | Common Controls |
|--------|----------------|
| Spoofing | MFA, strong authentication, certificate pinning, API key rotation |
| Tampering | Input validation, HMAC/signatures, integrity checks, parameterized queries |
| Repudiation | Audit logging, digital signatures, tamper-evident logs |
| Info Disclosure | Encryption at rest/transit, least-privilege access, secret management, error sanitization |
| Denial of Service | Rate limiting, input size limits, auto-scaling, circuit breakers |
| Elevation of Privilege | RBAC/ABAC, principle of least privilege, security testing, secure defaults |

## Best Practices

**Model early, keep it alive.** Threat model during design, not after implementation. When the architecture changes — a new integration, a shifted trust boundary, a different auth flow — update the model. A threat model that doesn't reflect the current system gives false confidence, which is worse than having no model at all.

**Make it a team exercise.** Threat modelling works because it forces different perspectives into the same room. Developers see the implementation shortcuts, architects see the structural risks, and operations people see the deployment gaps. Doing it alone defeats the purpose.

**Store models as code.** Save Threat Dragon JSON files in your repository alongside the source code they describe. This way threat models show up in pull request diffs, travel with the code through branches, and give AI tools concrete context to reason about when reviewing changes.

**Time-box sessions.** Limit initial threat modelling sessions to 60–90 minutes. Start with a high-level data flow diagram (Level 0) and decompose into more detailed diagrams in follow-up sessions. Trying to be exhaustive in one sitting leads to fatigue and diminishing returns.

**Use AI to review, not to create.** After the team completes a threat model, commit the Threat Dragon JSON file and ask AI to review it. Prompts like "review the threat model in `docs/threat-models/checkout-flow.json` and identify gaps" work well because the model is machine-readable and in-context. AI is good at spotting categories you forgot to consider; it's bad at understanding why your team made specific design trade-offs.

**Don't confuse threat modelling with penetration testing.** They complement each other. Threat modelling is a design-time activity that asks "what could go wrong?" Penetration testing is a verification activity that asks "can we actually exploit it?" Do both.

## References

- [OWASP Threat Dragon](https://owasp.org/www-project-threat-dragon/) — the recommended tool for creating machine-readable threat models
- [Threat Dragon GitHub](https://github.com/OWASP/threat-dragon) — source code, releases, and desktop installers
- [Threat Dragon Documentation](https://www.threatdragon.com/docs/) — user guides and configuration
- [OWASP Threat Modeling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html)
- [STRIDE Threat Model](https://learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-threats)
- [Threat Modeling Manifesto](https://www.threatmodelingmanifesto.org/)
