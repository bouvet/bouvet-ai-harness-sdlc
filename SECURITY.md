## Supported Versions

Only the latest published release is supported. Fixes are delivered in a new
release rather than as patches to older versions, and older tags do not receive
backported security fixes.

| Version | Supported |
| --- | --- |
| Latest release | Yes, best effort |
| Older releases | No |
| `main` between releases | Best effort, no guarantees |

Content marked **Experimental / Community Preview** (the
`ai-measurement-experimental` package) is outside this support scope.

## Reporting a Vulnerability

Please **do not** report security vulnerabilities through public GitHub issues, discussions, or pull requests.

Report vulnerabilities to:

- **sirt@bouvet.no**

For sensitive disclosures, please use Bouvet's published PGP key:

**PGP Fingerprint**

> 012D FE70 1795 13FD 764C 4B1E BC67 7614 1066 6254

When possible, include:

- Description of the vulnerability
- Affected components or versions
- Reproduction steps or proof of concept
- Potential impact
- Suggested remediation

Bouvet's policy on security incidents can be read on this [link](https://www.bouvet.no/rapportering-av-sikkerhetshendelser)

### Repository Maintainers

To help expedite investigation and remediation, reports related to this repository may also be sent to:

- **BouvetAIEnablementTeam@bouvet.no**

### Internal Bouvet Consultants

If you are a Bouvet employee or consultant, you can also contact the AI
Enablement Team through its internal Slack channel for security questions and
initial triage. Suspected vulnerabilities and sensitive details must still be
reported through the private channels above, not posted in Slack.

## Triage and Response

The Bouvet AI Enablement Team owns triage for this repository, with Bouvet SIRT
handling coordination for confirmed incidents.

Handling is best effort and no response time is contractually guaranteed. Reporters are kept
informed until the report is closed.

Because this repository ships configuration, instructions, and documentation
rather than a running service, remediation normally means a corrected release
that consumers choose to adopt. Consumers are responsible for updating their own
installations and for the security of the environments, credentials, and
external services they connect the harness to.

## Advisories, Deprecation, and Revocation

**What the distribution model supports.** Packages are installed from this
repository's git references using the APM CLI. In APM there is no mechanism 
to withdraw or disable a package that a consumer has installed.

**Consequence:** an installed copy stays in place until the consumer updates or
uninstalls it. Any remediation depends on consumers acting on published
information.

**Procedure for a confirmed vulnerability in released content:**

1. Fix on `main` and publish a new release containing the fix.
2. Publish a GitHub Security Advisory on this repository, stating affected
   versions, impact, workaround, and fixed version.
3. Record the issue in the release notes for the fixed release.
4. Where a package must not be used at all, mark it deprecated in its README and
   in the package table in [`README.md`](README.md), remove it from the umbrella `apm.yml`
   dependency list so new umbrella installs no longer receive it, and state the
   replacement or removal path.
5. Do not delete or rewrite published tags. Withdrawal is communicated, not
   enforced.

## Responsible Disclosure

We support responsible disclosure and ask that vulnerabilities are kept private until they have been investigated and remediated.
