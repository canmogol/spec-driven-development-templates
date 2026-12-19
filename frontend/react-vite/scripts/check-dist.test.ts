// @vitest-environment node
import { mkdtempSync, mkdirSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { budgetProblems, checkDist, cspProblems, inlineProblems } from "./check-dist.ts";
import { headerPolicy, pagePolicy } from "./csp.ts";

const META = `<meta http-equiv="Content-Security-Policy" content="${pagePolicy("https://api.example.invalid")}">`;

describe("inlineProblems", () => {
  it("accepts module scripts with a src", () => {
    expect(inlineProblems('<script type="module" crossorigin src="/assets/index-abc.js"></script>')).toEqual([]);
  });

  it.each([
    "<script>alert(1)</script>",
    '<script type="module">import "/x.js"</script>',
    '<script src="/a.js">alert(1)</script>',
    '<button onclick="go()">Go</button>',
    '<a href="javascript:go()">Go</a>',
    // End tags browsers accept although they carry whitespace or junk before the ">" (CodeQL js/bad-tag-filter).
    "<script>alert(1)</script\t\n bar>",
    "<SCRIPT>alert(1)</SCRIPT foo>",
  ])("refuses %s", (html) => {
    expect(inlineProblems(html)).not.toEqual([]);
  });
});

describe("cspProblems", () => {
  it("accepts the page policy", () => {
    expect(cspProblems(META)).toEqual([]);
  });

  it("refuses a page without a policy", () => {
    expect(cspProblems("<html></html>")).toEqual(["no Content-Security-Policy meta tag"]);
  });

  it.each(["script-src 'self' 'unsafe-inline'", "script-src *", "script-src 'self' 'unsafe-eval'"])(
    "refuses %s",
    (extra) => {
      const html = `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; object-src 'none'; base-uri 'none'; ${extra}">`;
      expect(cspProblems(html)).not.toEqual([]);
    },
  );

  function withConnect(sources: string): string {
    return `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; object-src 'none'; base-uri 'none'; connect-src ${sources}">`;
  }

  it.each(["'self'", "https://api.example.invalid", "http://127.0.0.1:8080", "http://[::1]:8080"])(
    "accepts connect-src %s",
    (sources) => {
      expect(cspProblems(withConnect(sources))).toEqual([]);
    },
  );

  it.each([
    "*",
    "https:",
    "http:",
    "'self' https://api.example.invalid",
    "https://a.example.invalid https://b.example.invalid",
    "https://*.example.invalid",
    "https://api.example.invalid/v1",
    "data:",
    "'none'",
  ])("refuses connect-src %s", (sources) => {
    expect(cspProblems(withConnect(sources))).toEqual([
      `connect-src must be 'self' or exactly one http(s) origin, got ${JSON.stringify(sources)}`,
    ]);
  });

  it("reads a policy whose quotes the build wrote as character references", () => {
    expect(cspProblems(withConnect("&#39;self&#39;").replaceAll("'", "&#39;"))).toEqual([]);
    expect(cspProblems(withConnect("&#x27;self&#x27; *"))).toEqual([
      `connect-src must be 'self' or exactly one http(s) origin, got "'self' *"`,
    ]);
  });

  it("refuses a policy without connect-src", () => {
    const html = `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; object-src 'none'; base-uri 'none'">`;
    expect(cspProblems(html)).toEqual(["the policy has no connect-src"]);
  });

  it("lets the page reach its own origin, or the API's origin only", () => {
    expect(pagePolicy("")).toContain("connect-src 'self';");
    expect(pagePolicy("https://api.example.invalid/v1")).not.toContain("connect-src 'self'");
  });

  it("adds frame-ancestors only to the header policy", () => {
    expect(pagePolicy("https://api.example.invalid/v1")).toContain("connect-src https://api.example.invalid;");
    expect(pagePolicy("https://api.example.invalid")).not.toContain("frame-ancestors");
    expect(headerPolicy("https://api.example.invalid")).toContain("frame-ancestors 'none'");
  });
});

describe("budgetProblems", () => {
  it("passes within the budget and fails over it", () => {
    expect(budgetProblems({ js: 10, css: 10 }, { js: 10, css: 10 })).toEqual([]);
    expect(budgetProblems({ js: 11, css: 10 }, { js: 10, css: 10 })).toEqual([
      "js is 11 gzip bytes, over the budget of 10",
    ]);
  });
});

describe("checkDist", () => {
  function dist(html: string): string {
    const root = mkdtempSync(join(tmpdir(), "dist-"));
    mkdirSync(join(root, "assets"));
    writeFileSync(join(root, "index.html"), html);
    writeFileSync(join(root, "assets", "index.js"), "console.log(1);\n");
    writeFileSync(join(root, "third-party-notices.md"), "# Third-party notices\n");
    return root;
  }

  it("passes a clean build", () => {
    const { problems, report } = checkDist(
      dist(`<head>${META}</head><script type="module" src="/assets/index.js"></script>`),
    );
    expect(problems).toEqual([]);
    expect(report.join("\n")).toContain("assets/index.js");
  });

  it("names the file of an inline script", () => {
    const { problems } = checkDist(dist(`<head>${META}</head><script>alert(1)</script>`));
    expect(problems).toEqual([expect.stringMatching(/^index\.html: inline <script>/)]);
  });

  it("fails a build without the license notices", () => {
    const root = dist(`<head>${META}</head><script type="module" src="/assets/index.js"></script>`);
    rmSync(join(root, "third-party-notices.md"));
    expect(checkDist(root).problems).toEqual([expect.stringMatching(/^no third-party-notices\.md/)]);
  });
});
