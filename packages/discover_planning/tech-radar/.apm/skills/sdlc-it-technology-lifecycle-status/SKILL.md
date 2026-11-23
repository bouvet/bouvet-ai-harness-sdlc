---
name: sdlc-it-technology-lifecycle-status
description: "Create, update, and visualize a delivery Technology Radar using the Thoughtworks Build-Your-Own-Radar (BYOR) format. Manages entries in a `delivery-tech-radar/tech-radar.json` file under the project's configured docs root and provides Docker instructions to view the radar locally. Use when adding a technology to the radar, updating a technology's ring, removing or retiring a technology, generating or reviewing the tech radar JSON, or viewing the radar. Triggers on mentions of tech radar, technology radar, update radar, add to radar, radar entry, lifecycle status, adopt or retire technology."
---

# Technology Radar Management Skill

Manage a delivery team's Technology Radar by creating and updating entries in `{{DOCS_ROOT}}/delivery-tech-radar/tech-radar.json`. The JSON file is compatible with [Thoughtworks Build-Your-Own-Radar (BYOR)](https://github.com/thoughtworks/build-your-own-radar) and can be viewed locally via Docker.

## Output location

Resolve `{{DOCS_ROOT}}` from the `## Bouvet-AI-Harness config` section of `copilot-instructions.md` or `AGENTS.md` (line `` `{{DOCS_ROOT}}:<path>` ``, e.g. `` `{{DOCS_ROOT}}:docs` ``) before reading or creating files; trim any trailing slash. Never create a literal `{{DOCS_ROOT}}` folder. If that section or the docs root value is missing, ask the user for the root (default `docs`, e.g. `decisions`), add the section to `copilot-instructions.md` (or `AGENTS.md`), then proceed.

## JSON Entry Schema

Each entry in `tech-radar.json` is an object with these fields:

| Field | Type | Allowed Values | Description |
|-------|------|---------------|-------------|
| `name` | string | any | Technology name |
| `ring` | string | `adopt`, `trial`, `assess`, `hold` | Lifecycle ring (lowercase) |
| `quadrant` | string | `techniques`, `platforms`, `tools`, `languages & frameworks` | Category (lowercase) |
| `isNew` | string | `"TRUE"`, `"FALSE"` | `"TRUE"` if appearing on the radar for the first time |
| `description` | string | any | Brief rationale for the ring placement |

## Rings

| Ring | Definition | Action |
|------|-----------|--------|
| **adopt** | Proven, recommended for broad use | Use by default for new projects |
| **trial** | Worth pursuing in projects that can handle the risk | Use in non-critical or greenfield projects |
| **assess** | Worth exploring to understand fit | Research, prototype, or spike only |
| **hold** | Do not start new work with this technology | Maintain existing usage, do not expand |

> **Retiring a technology**: There is no `retire` ring. For technologies being actively migrated away from, set ring to `hold` and prefix the description with `"RETIRING: "`.

## Quadrants

| Quadrant | What Belongs Here |
|----------|------------------|
| **techniques** | Processes, practices, methodologies (e.g. trunk-based development, pair programming, BDD) |
| **platforms** | Infrastructure, runtime environments, cloud services (e.g. Kubernetes, Azure Container Apps, GitHub Actions) |
| **tools** | Developer tools, build systems, testing tools, IDEs (e.g. ESLint, Docker, Terraform, VS Code) |
| **languages & frameworks** | Programming languages and application frameworks (e.g. TypeScript, React, .NET, Python) |

## Workflow

1. **Read** the existing `{{DOCS_ROOT}}/delivery-tech-radar/tech-radar.json`. If the file is empty or missing, start with an empty array `[]`.
2. **Gather evidence** for the placement before choosing a ring: an `sdlc-it-technology-minor-evaluate` result, a related ADR, project experience, or security and maintenance data.
3. **Determine the ring** (`adopt`, `trial`, `assess`, or `hold`) using the Ring Movement Guide below.
4. **Determine the quadrant** (`techniques`, `platforms`, `tools`, or `languages & frameworks`).
5. **Set `isNew`** to `"TRUE"` if adding a new entry that did not previously exist in the file, `"FALSE"` if updating an existing entry.
6. **For retiring technologies**: set ring to `hold` and prefix the description with `"RETIRING: "`.
7. **If the technology already exists** in the JSON array (match by `name`, case-insensitive), update that entry in place. Otherwise append a new entry.
8. **Write the rationale** in `description`, citing the evidence from step 2 (for example `See ADR 0012` or `Evaluated 2026-03, score 13/16`).
9. **Write** the updated JSON array back to `{{DOCS_ROOT}}/delivery-tech-radar/tech-radar.json`, pretty-printed with 2-space indentation.
10. **Show the user** the Docker command to view the radar (see Viewing the Radar below).

## Entry Template

```json
{
  "name": "{{TECHNOLOGY_NAME}}",
  "ring": "{{adopt | trial | assess | hold}}",
  "quadrant": "{{techniques | platforms | tools | languages & frameworks}}",
  "isNew": "{{TRUE | FALSE}}",
  "description": "{{RATIONALE_FOR_RING_PLACEMENT}}"
}
```

## Example: tech-radar.json

```json
[
  {
    "name": "TypeScript",
    "ring": "adopt",
    "quadrant": "languages & frameworks",
    "isNew": "FALSE",
    "description": "Strongly typed JavaScript superset. Mature ecosystem, excellent tooling, broad team competence."
  },
  {
    "name": "Dapr",
    "ring": "trial",
    "quadrant": "platforms",
    "isNew": "TRUE",
    "description": "Distributed application runtime simplifying microservice patterns. Evaluating for sidecar-based service invocation."
  },
  {
    "name": "Trunk-Based Development",
    "ring": "adopt",
    "quadrant": "techniques",
    "isNew": "FALSE",
    "description": "Short-lived branches merged frequently to main. Reduces integration risk and supports continuous delivery."
  },
  {
    "name": "Terraform",
    "ring": "adopt",
    "quadrant": "tools",
    "isNew": "FALSE",
    "description": "Infrastructure as code tool for provisioning cloud resources. Well-established in the team."
  },
  {
    "name": "jQuery",
    "ring": "hold",
    "quadrant": "languages & frameworks",
    "isNew": "FALSE",
    "description": "RETIRING: Legacy DOM manipulation library. Migrate remaining usage to vanilla JS or React."
  }
]
```

## Viewing the Radar Locally

Pull and run the BYOR Docker image, mounting the directory containing `tech-radar.json`:

```bash
docker pull wwwthoughtworks/build-your-own-radar
docker run --rm -p 8080:80 \
  -e SERVER_NAMES="localhost 127.0.0.1" \
  -v {{ABSOLUTE_PATH_TO_REPO}}/{{DOCS_ROOT}}/delivery-tech-radar:/opt/build-your-own-radar/files \
  wwwthoughtworks/build-your-own-radar:latest
```

Then open the radar directly at:

```
http://localhost:8080/?documentId=http%3A%2F%2Flocalhost%3A8080%2Ffiles%2Ftech-radar.json
```

> **Windows note**: Use forward slashes or quote the path, e.g. `-v "C:/dev/my-repo/{{DOCS_ROOT}}/delivery-tech-radar:/opt/build-your-own-radar/files"`.

> **Note**: The BYOR Docker image copies sample files (`radar.csv`, `radar.json`) into the mounted volume on startup. These are test fixtures baked into the container's startup script and cannot be prevented. Add them to `.gitignore` so only `tech-radar.json` is tracked:
> ```
> {{DOCS_ROOT}}/delivery-tech-radar/radar.csv
> {{DOCS_ROOT}}/delivery-tech-radar/radar.json
> ```

## Ring Movement Guide

### Move to adopt when:
- Successfully trialed in 2+ projects
- Team has strong competence
- Good security and maintenance track record
- Clear strategic fit

### Move to trial when:
- Promising technology with growing ecosystem
- Team wants hands-on experience in a real project
- Acceptable risk for non-critical workloads

### Move to assess when:
- New technology worth investigating
- No hands-on experience yet
- Potential strategic value identified

### Move to hold when:
- Ecosystem is stagnating or declining
- Better alternatives have emerged
- Security concerns are increasing
- Strategic direction has shifted

### Mark as retiring (hold + "RETIRING:" prefix) when:
- Technology is end-of-life or unmaintained
- Critical unpatched vulnerabilities exist
- Migration path to replacement is clear
- Ongoing maintenance cost exceeds migration cost

## Review Cadence

| Ring | Review Frequency |
|------|-----------------|
| adopt / trial | Annually |
| assess | Quarterly (time-box exploration) |
| hold | Every 6 months (may escalate to retiring) |
| hold (RETIRING) | Monthly until migration is complete, then remove entry |
