# Bouvet Harness Backlog (Azure DevOps)

Backlog management workflows for creating and publishing work items to Azure DevOps.

Install from GitHub:

```bash
apm install bouvet/bouvet-ai-harness-sdlc/packages/discover_planning/backlog-azure-devops --target copilot
```

Includes:

- `sdlc-delivery-backlog-management`
- `devops` — official Azure DevOps remote MCP server (HTTP transport)

The package wires the [official Azure DevOps remote MCP server](https://github.com/microsoft/azure-devops-mcp)
into every detected harness, pointing at the hosted endpoint:

```
https://mcp.dev.azure.com/${input:azure-devops-org}
```

The `${input:azure-devops-org}` placeholder makes VS Code prompt for your Azure DevOps
organization at server start and cache the answer (see the
[manifest schema reference](https://microsoft.github.io/apm/reference/manifest-schema/#424-variable-references-in-headers-and-env)).
`${input:...}` is only supported on the `vscode` target, so the organization prompt only
works when the consuming project targets VS Code. The server is configured with the `wit,work` toolsets and read/write access via
HTTP headers:

```
X-MCP-Toolsets: wit,work
X-MCP-Readonly: false
```

## Guidance

- Prefer business value, outcomes, and acceptance criteria over implementation-first task descriptions.
- Confirm project, team, and board configuration before publishing work items.

## Service boundary

This package configures a write-enabled remote service; it does not host or
redistribute Azure DevOps. The consuming customer controls the Azure DevOps
organization, identity, permissions, data sent to the service, provider terms,
and incurred usage. Review proposed work-item changes before execution and grant
the identity only the permissions required for the intended project.

The bundled `extract_github_links.py` helper processes supplied work-item JSON
locally and uses only the Python standard library. Its package SBOM is recorded
in [`SBOM.spdx.json`](SBOM.spdx.json).
