import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";

// The built page calls the API on its own origin (VITE_API_URL is empty unless set). Most tests answer for it with
// page.route, so they control every answer, error states included; one goes through `vite preview`'s proxy to the
// backend (the stand-in, or the real one with E2E_BACKEND). For a control the page changes only after the server
// answers (a checkbox, a toggle), click() it and then expect the new state; check() fails when the state doesn't
// change at once.
const health = "**/health";

function collectCspViolations(page: Page): string[] {
  const violations: string[] = [];
  page.on("console", (msg) => {
    if (msg.type() === "error" && msg.text().includes("Content Security Policy")) violations.push(msg.text());
  });
  return violations;
}

for (const width of [360, 768, 1280]) {
  test(`shows the API status at ${String(width)}px`, async ({ page }) => {
    await page.setViewportSize({ width, height: 800 });
    const violations = collectCspViolations(page);
    await page.route(health, (route) => route.fulfill({ json: { status: "ok" } }));
    await page.goto("/");
    await page.getByRole("button", { name: "Check the API" }).click();
    await expect(page.getByTestId("health-status")).toHaveText("ok");
    expect(violations).toEqual([]);
  });
}

test("reaches the backend through the preview proxy, on its own origin", async ({ page }) => {
  // No page.route: the request goes to `vite preview`, which forwards it to the backend.
  const violations = collectCspViolations(page);
  const request = page.waitForRequest(health);
  await page.goto("/");
  await page.getByRole("button", { name: "Check the API" }).click();
  expect(new URL((await request).url()).origin).toBe(new URL(page.url()).origin);
  await expect(page.getByTestId("health-status")).toHaveText("ok");
  expect(violations).toEqual([]);
});

test("shows an error when the API fails", async ({ page }) => {
  await page.route(health, (route) => route.fulfill({ status: 503, json: { error: "down" } }));
  await page.goto("/");
  await page.getByRole("button", { name: "Check the API" }).click();
  await expect(page.getByRole("alert")).toHaveText("The API answered 503.");
});

test("has no accessibility violations, before and after a check", async ({ page }) => {
  await page.route(health, (route) => route.fulfill({ status: 503, json: {} }));
  await page.goto("/");
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
  await page.getByRole("button", { name: "Check the API" }).click();
  await expect(page.getByRole("alert")).toBeVisible();
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
});

test("sends the security headers and enforces the CSP", async ({ page }) => {
  const response = await page.goto("/");
  const headers = response?.headers() ?? {};
  expect(headers["content-security-policy"]).toContain("frame-ancestors 'none'");
  expect(headers["x-content-type-options"]).toBe("nosniff");
  // A request to an origin the policy doesn't name is blocked by the browser, as a connect-src violation.
  const violated = await page.evaluate(async () => {
    const seen = new Promise<string>((resolve) => {
      document.addEventListener("securitypolicyviolation", (e) => {
        resolve(e.effectiveDirective);
      });
    });
    await fetch("https://elsewhere.example.invalid/").catch(() => undefined);
    return seen;
  });
  expect(violated).toBe("connect-src");
  // So is inline script.
  const ran = await page.evaluate(() => {
    const s = document.createElement("script");
    s.textContent = "document.body.dataset.inline = 'ran'";
    document.body.append(s);
    return document.body.dataset["inline"] === "ran";
  });
  expect(ran).toBe(false);
});

test("serves the license notices and the files they link", async ({ request }) => {
  const notices = await request.get("/third-party-notices.md");
  expect(notices.status()).toBe(200);
  const text = await notices.text();
  expect(text).toContain("# Third-party notices");
  const link = /\]\((third-party-licenses\/[^()\s]+)\)/.exec(text)?.[1];
  expect(link).toBeDefined();
  expect((await request.get(`/${link ?? ""}`)).status()).toBe(200);
});
