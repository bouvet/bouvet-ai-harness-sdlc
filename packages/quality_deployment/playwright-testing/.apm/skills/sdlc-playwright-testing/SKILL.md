---
name: sdlc-playwright-testing
description: "Create, update, and debug Playwright E2E/browser tests. Supports approved Playwright MCP, plus MCP-less fallback via Playwright CLI, codegen, traces, screenshots, app source, and temporary specs. Use for UI flows, page objects, selectors, assertions, config, flaky tests, and failure diagnosis. Do not use for unit, API-only, load, or non-browser tests."
---

# Playwright Testing

Create and maintain browser-based end-to-end tests using Playwright. Use MCP-assisted browser exploration when the consumer repository or user environment has already approved it. Otherwise use the MCP-less workflow in `references/mcp-less-fallback.md`.

## Governance Boundary

MCP setup is intentionally outside this APM package. Do not add or modify MCP configuration unless the user explicitly asks for it and the repository's governance allows it.

Before starting, determine the available mode:

- **MCP-assisted**: Playwright MCP tools are already configured and available. Use the interactive workflow below.
- **MCP-less**: MCP tools are unavailable, unapproved, or out of scope. Use `references/mcp-less-fallback.md`.

If the user asks to configure MCP, explain that this is a consumer governance decision and provide configuration guidance only after confirmation. If the user does not ask to configure MCP, do not introduce it.

## Optional MCP Setup Reference

When MCP is approved by the consuming team, test assertion tools such as `browser_generate_locator` and `browser_verify_*` require the `testing` capability:

```json
{
  "mcpServers": {
    "playwright": {
      "command": "npx",
      "args": ["@playwright/mcp@0.0.81", "--caps=testing"]
    }
  }
}
```

## Workflow

The core loop is: explore -> identify -> verify -> write -> debug.

Use MCP tools only when available. Without MCP, follow the bundled fallback reference and use Playwright CLI, source inspection, traces, screenshots, and temporary exploratory specs to collect equivalent evidence.

### 1. Explore the Application

MCP-assisted mode: navigate to the page under test and capture its accessibility snapshot. The snapshot returns a structured tree of interactive elements, roles, names, and values.

- Use `browser_navigate` to open `{{BASE_URL}}{{PAGE_PATH}}`
- Use `browser_snapshot` to capture the accessibility tree
- Read the snapshot to understand which elements exist, what roles they have, and what their accessible names are

The snapshot is more reliable than screenshots for selector authoring because it exposes the same semantic structure Playwright's recommended locators query.

MCP-less mode: inspect existing tests, route/component source, labels, roles, `data-testid` usage, and run targeted Playwright CLI commands. See `references/mcp-less-fallback.md`.

### 2. Identify Elements and Generate Locators

Once the page structure is visible, pick the elements the test needs and generate Playwright locators for them.

- Find elements in the snapshot by role and accessible name, for example `button "Submit"` or `textbox "Email"`
- Use `browser_generate_locator` with the element's `ref` from the snapshot
- Collect locators for all elements needed in the test scenario

Prefer selectors based on what users and assistive technology can perceive, not CSS classes or DOM structure.

### 3. Verify Behavior Interactively

MCP-assisted mode: before writing test code, walk through the user flow in the live browser.

- Use `browser_click`, `browser_type`, and `browser_fill_form` for user actions
- Use `browser_verify_element_visible`, `browser_verify_text_visible`, and `browser_verify_value` for checks
- Use `browser_snapshot` after interactions to see how the page changed
- Use `browser_wait_for` when actions trigger async updates

If the live flow does not behave as expected, investigate the product behavior before writing the test.

MCP-less mode: create a temporary exploratory spec or use `npx playwright codegen {{URL}}`, then run the resulting flow locally and inspect traces/screenshots before converting it into maintainable tests.

### 4. Write the Test

Translate the exploration into Playwright test code. Use page objects to keep selectors and actions maintainable.

```typescript
// {{TEST_FILE_PATH}}.spec.ts
import { test, expect } from "@playwright/test";
import { {{PageObject}} } from "./pages/{{page-object-file}}";

test.describe("{{Feature}} - {{Scenario Group}}", () => {
  let page: {{PageObject}};

  test.beforeEach(async ({ page: browserPage }) => {
    page = new {{PageObject}}(browserPage);
    await page.goto();
  });

  test("should {{EXPECTED_BEHAVIOR}} when {{USER_ACTION}}", async () => {
    await page.{{action}}({{INPUT}});
    await expect(page.{{locator}}).{{assertion}}({{EXPECTED}});
  });
});
```

```typescript
// pages/{{page-name}}.page.ts
import { type Page, type Locator } from "@playwright/test";

export class {{PageName}}Page {
  readonly page: Page;
  readonly {{elementName}}: Locator;
  readonly {{anotherElement}}: Locator;

  constructor(page: Page) {
    this.page = page;
    this.{{elementName}} = page.getByRole("{{role}}", { name: "{{accessible name}}" });
    this.{{anotherElement}} = page.getByTestId("{{test-id}}");
  }

  async goto() {
    await this.page.goto("{{PAGE_URL}}");
  }

  async {{actionMethod}}({{params}}: string) {
    await this.{{elementName}}.fill({{params}});
    await this.page.getByRole("button", { name: "Submit" }).click();
  }
}
```

### 5. Debug Failures

Use MCP tools to inspect live state when available. Without MCP, use Playwright traces, screenshots, videos, HTML snapshots from test output, console logs, and network logs.

- `browser_snapshot` - capture current page state
- `browser_console_messages` - check JavaScript errors or warnings
- `browser_network_requests` - inspect failed or pending API calls
- `browser_take_screenshot` - capture visual state when the accessibility tree is not enough

| Problem | Solution |
| --- | --- |
| Element not found | Run `browser_snapshot`; check whether the element exists, is inside an iframe, or has a different accessible name |
| Flaky timing | Replace `waitForTimeout` with auto-waiting assertions or `browser_wait_for` |
| Passes locally, fails in CI | Enable traces, check viewport/font differences, and run headless locally |
| Authentication overhead | Use `storageState` in config to reuse login state |
| Slow suite | Run independent tests in parallel with `test.describe.configure({ mode: "parallel" })` |

Useful commands:

```bash
npx playwright test --ui
npx playwright test {{TEST_FILE}}.spec.ts
npx playwright show-trace trace.zip
npx playwright codegen {{URL}}
```

## Reference

For comprehensive MCP-less instructions, read `references/mcp-less-fallback.md`.

### Selector Priority

Use these selectors in order of preference. Prefer `browser_generate_locator` output over hand-written selectors.

| Priority | Selector | Example | Why |
| --- | --- | --- | --- |
| 1 | `getByRole` | `getByRole("button", { name: "Save" })` | Reflects accessibility, resilient to DOM changes |
| 2 | `getByLabel` | `getByLabel("Email address")` | Tied to visible label text |
| 3 | `getByPlaceholder` | `getByPlaceholder("Search...")` | Visible to users |
| 4 | `getByText` | `getByText("Welcome back")` | Visible content |
| 5 | `getByTestId` | `getByTestId("submit-btn")` | Stable, but not user-facing |
| 6 | CSS/XPath | `locator(".btn-primary")` | Last resort; fragile |

### Common Assertions

```typescript
await expect(page.locator).toBeVisible();
await expect(page.locator).toHaveText("{{TEXT}}");
await expect(page.locator).toContainText("{{X}}");
await expect(page.locator).toHaveValue("{{VAL}}");
await expect(page.locator).toBeDisabled();
await expect(page.page).toHaveURL(/{{PATTERN}}/);
await expect(page.page).toHaveTitle("{{TITLE}}");
await expect(page.locator).toHaveCount({{N}});
```

### Configuration Template

```typescript
// playwright.config.ts
import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  testDir: "./e2e",
  timeout: 30_000,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  reporter: [["html", { open: "never" }]],
  use: {
    baseURL: "{{BASE_URL}}",
    trace: "on-first-retry",
    screenshot: "only-on-failure",
  },
  projects: [
    { name: "chromium", use: { ...devices["Desktop Chrome"] } },
    { name: "firefox", use: { ...devices["Desktop Firefox"] } },
    { name: "mobile", use: { ...devices["iPhone 14"] } },
  ],
  webServer: {
    command: "{{DEV_SERVER_COMMAND}}",
    url: "{{BASE_URL}}",
    reuseExistingServer: !process.env.CI,
  },
});
```

### Playwright MCP Tools Quick Reference

Exploration:

| Tool | Purpose |
| --- | --- |
| `browser_navigate` | Open a URL in the browser |
| `browser_snapshot` | Capture the accessibility tree |
| `browser_console_messages` | Return console output |
| `browser_network_requests` | List network requests since page load |
| `browser_tabs` | List, create, close, or switch browser tabs |

Interaction:

| Tool | Purpose |
| --- | --- |
| `browser_click` | Click an element by snapshot ref |
| `browser_type` | Type text into an editable element |
| `browser_fill_form` | Fill multiple form fields |
| `browser_select_option` | Select a dropdown option |
| `browser_press_key` | Press a keyboard key |
| `browser_hover` | Hover over an element |
| `browser_file_upload` | Upload files to a file input |
| `browser_drag` | Drag and drop between elements |
| `browser_wait_for` | Wait for text to appear/disappear or time to pass |
| `browser_handle_dialog` | Accept or dismiss dialogs |

Test authoring, requires `--caps=testing`:

| Tool | Purpose |
| --- | --- |
| `browser_generate_locator` | Generate a Playwright locator from a snapshot ref |
| `browser_verify_element_visible` | Assert an element with a given role and name is visible |
| `browser_verify_text_visible` | Assert specific text is visible |
| `browser_verify_list_visible` | Assert a list with expected items is visible |
| `browser_verify_value` | Assert an element has an expected value |

Capture:

| Tool | Purpose |
| --- | --- |
| `browser_take_screenshot` | Save a screenshot |
| `browser_evaluate` | Run JavaScript on the page |
| `browser_run_code` | Run a Playwright snippet in browser context |

## Best Practices

Do:

- Use `browser_snapshot` to discover accessible names
- Use `browser_generate_locator` to produce selectors
- Use page objects to encapsulate selectors and actions
- Prefer user-facing selectors such as `getByRole` and `getByLabel`
- Test user workflows, not implementation details
- Use `test.step()` to annotate logical sections within long tests
- Verify flows with MCP tools when available, otherwise with codegen, temporary specs, traces, and screenshots

Do not:

- Guess selectors from HTML source
- Use `page.waitForTimeout()` for synchronization
- Put selectors directly in test files
- Test every UI permutation in Playwright
- Rely on test execution order
