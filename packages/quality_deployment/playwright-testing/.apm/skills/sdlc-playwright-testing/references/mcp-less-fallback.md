# MCP-less Playwright Fallback

Use this workflow when Playwright MCP is not configured, not approved, or not appropriate for the consumer repository. Do not add MCP config as part of this fallback.

## Operating Principle

The fallback replaces live MCP exploration with repository evidence and Playwright's own tooling:

- Existing Playwright tests and page objects
- Application routes, components, labels, roles, and `data-testid` conventions
- `npx playwright test` output
- Playwright traces, screenshots, videos, and HTML reports
- `npx playwright codegen` when an interactive local browser is acceptable
- Temporary exploratory specs that are removed or converted before final delivery

## 1. Discover The Test Setup

Identify the package manager, Playwright config, test directory, base URL, and dev-server command.

```bash
find . -maxdepth 3 \( -name "playwright.config.*" -o -name "package.json" \)
npx playwright --version
npx playwright test --list
```

Read:

- `playwright.config.*`
- Existing `*.spec.*` files
- Existing page objects or test helpers
- CI workflow for browser install and test command

If Playwright is not installed, do not add it silently. Tell the user what would be added and ask before introducing dependencies.

## 2. Derive Selectors From Source

Prefer user-facing locators. Inspect component templates and rendered labels before choosing selectors.

Selector priority:

1. `getByRole(role, { name })`
2. `getByLabel(label)`
3. `getByPlaceholder(text)`
4. `getByText(text)`
5. `getByTestId(id)`
6. CSS/XPath only as last resort

Useful searches:

```bash
rg -n "aria-label|role=|data-testid|getByRole|getByLabel|getByTestId|<label|placeholder" .
rg -n "route|path|href|to=|router|pages|app/" .
```

When selectors are uncertain, write the test with the most user-visible locator and validate by running it. Avoid inventing `data-testid` unless the repo already uses it or the UI has no stable accessible selector.

## 3. Explore Without MCP

Use one of these methods.

### Codegen

Use when a local browser is acceptable:

```bash
npx playwright codegen {{BASE_URL}}{{PAGE_PATH}}
```

Keep generated code as evidence, not final structure. Convert it into clean tests and page objects.

### Temporary Exploratory Spec

Create a short temporary spec to print or assert page state:

```typescript
import { test, expect } from "@playwright/test";

test("explore {{FLOW_NAME}}", async ({ page }) => {
  await page.goto("{{PAGE_PATH}}");
  await expect(page.getByRole("heading", { name: "{{HEADING}}" })).toBeVisible();
  await page.screenshot({ path: "test-results/explore-{{FLOW_NAME}}.png", fullPage: true });
});
```

Run it:

```bash
npx playwright test {{TEMP_SPEC}} --headed --trace on --project=chromium
```

Remove the temporary spec or convert it into a final test before finishing.

### Existing App-Level Test Hooks

If the app has seeded users, test fixtures, Storybook, route mocks, or local API stubs, reuse them. Do not create a new harness if a local convention already exists.

## 4. Write Maintainable Tests

Follow existing repo style. If no style exists, use Playwright fixtures and direct locators for small flows. Introduce a page object only when it reduces repetition across tests.

Concrete test example:

```typescript
import { test, expect } from "@playwright/test";

test.describe("login", () => {
  test("shows validation for missing credentials", async ({ page }) => {
    await page.goto("/login");
    await page.getByRole("button", { name: "Sign in" }).click();
    await expect(page.getByText("Email is required")).toBeVisible();
    await expect(page.getByText("Password is required")).toBeVisible();
  });
});
```

Page object example:

```typescript
import { type Locator, type Page } from "@playwright/test";

export class LoginPage {
  readonly email: Locator;
  readonly password: Locator;
  readonly submit: Locator;

  constructor(private readonly page: Page) {
    this.email = page.getByLabel("Email");
    this.password = page.getByLabel("Password");
    this.submit = page.getByRole("button", { name: "Sign in" });
  }

  async goto() {
    await this.page.goto("/login");
  }

  async signIn(email: string, password: string) {
    await this.email.fill(email);
    await this.password.fill(password);
    await this.submit.click();
  }
}
```

## 5. Debug Failures

Run targeted tests with trace and headed mode:

```bash
npx playwright test {{TEST_FILE}} --project=chromium --trace on
npx playwright show-trace test-results/**/trace.zip
npx playwright test {{TEST_FILE}} --headed --debug
```

If the failure is selector-related:

- Check whether accessible text differs from the source expectation
- Check conditional rendering, feature flags, viewport differences, auth state
- Prefer improving accessible labels over adding brittle selectors

If the failure is timing-related:

- Use web-first assertions such as `await expect(locator).toBeVisible()`
- Wait for domain-specific UI state, not arbitrary time
- Avoid `page.waitForTimeout()`

If the failure is data-related:

- Seed deterministic data
- Mock unstable external services using existing repo conventions
- Isolate tests from shared mutable state

## 6. Completion Checklist

Before delivering:

- Final tests compile
- Temporary exploratory specs removed or converted
- `npx playwright test {{RELEVANT_SCOPE}}` passes, or failure is reported with evidence
- Selectors follow repository conventions
- New page objects are justified by reuse
- Trace/screenshots reviewed for failing tests
- No MCP config added unless explicitly requested
