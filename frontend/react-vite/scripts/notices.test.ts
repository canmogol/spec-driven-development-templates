// @vitest-environment node
import { mkdirSync, mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import {
  bundledPackages,
  noticeFiles,
  noticeLinks,
  noticesPlugin,
  noticesProblems,
  unlistedPackages,
} from "./notices.ts";

function tree(files: Record<string, string>): string {
  const root = mkdtempSync(join(tmpdir(), "notices-"));
  for (const [path, text] of Object.entries(files)) {
    mkdirSync(join(root, path, ".."), { recursive: true });
    writeFileSync(join(root, path), text);
  }
  return root;
}

const NOTICES = "| `react` | [third-party-licenses/react@1.0.0/LICENSE](third-party-licenses/react@1.0.0/LICENSE) |\n";

describe("noticeFiles", () => {
  it("serves the notices at /third-party-notices.md and the license files at their own paths", () => {
    const root = tree({
      "THIRD-PARTY-NOTICES.md": NOTICES,
      "third-party-licenses/MIT.txt": "MIT",
      "third-party-licenses/react@1.0.0/LICENSE": "react",
    });
    const files = noticeFiles(root);
    expect([...files.keys()]).toEqual([
      "third-party-notices.md",
      "third-party-licenses/MIT.txt",
      "third-party-licenses/react@1.0.0/LICENSE",
    ]);
    expect(files.get("third-party-notices.md")?.toString()).toBe(NOTICES);
  });

  it("fails without the notices, naming the command that writes them", () => {
    expect(() => noticeFiles(tree({}))).toThrow(/third_party_notices\.py update frontend/);
  });
});

describe("noticeLinks", () => {
  it("lists relative links and leaves out web addresses and anchors", () => {
    const md = "[a](third-party-licenses/a.txt) [b](https://example.invalid/b) [c](#c) [d](mailto:x@example.invalid)";
    expect(noticeLinks(md)).toEqual(["third-party-licenses/a.txt"]);
  });
});

describe("noticesProblems", () => {
  it("accepts a bundle with every linked file", () => {
    const dist = tree({ "third-party-notices.md": NOTICES, "third-party-licenses/react@1.0.0/LICENSE": "react" });
    expect(noticesProblems(dist)).toEqual([]);
  });

  it("refuses a bundle without the notices", () => {
    expect(noticesProblems(tree({ "index.html": "" }))).toEqual([
      "no third-party-notices.md: the build didn't add the license notices",
    ]);
  });

  it("refuses a link with no file, and one that leaves the bundle", () => {
    const dist = tree({ "third-party-notices.md": `${NOTICES}[x](../secret.txt)\n` });
    expect(noticesProblems(dist)).toEqual([
      "third-party-notices.md links third-party-licenses/react@1.0.0/LICENSE, which isn't in the bundle",
      "third-party-notices.md links ../secret.txt, which isn't in the bundle",
    ]);
  });
});

describe("unlistedPackages", () => {
  // T4: a package installed with -D but imported by the page ships with no row; the build must stop.
  const ids = [
    "/app/node_modules/react/index.js",
    "/app/node_modules/@scope/ui/dist/button.js",
    "/app/node_modules/react/node_modules/inner/x.js",
    "\0vite/modulepreload-polyfill.js",
    "/app/src/App.tsx",
  ];

  it("names the packages the bundle's modules come from", () => {
    expect(bundledPackages(ids)).toEqual(["@scope/ui", "inner", "react"]);
  });

  it("lists the bundled packages that have no row in the notices", () => {
    expect(unlistedPackages(ids, NOTICES)).toEqual(["@scope/ui", "inner"]);
  });

  it("fails the build for a bundled package with no row", () => {
    const root = tree({ "THIRD-PARTY-NOTICES.md": NOTICES });
    const errors: string[] = [];
    const context = {
      getModuleIds: () => ids.values(),
      emitFile: () => "",
      error: (message: string): never => {
        errors.push(message);
        throw new Error(message);
      },
    };
    const hook = noticesPlugin(root).generateBundle as unknown as (this: typeof context) => void;
    expect(() => {
      hook.call(context);
    }).toThrow(/@scope\/ui, inner/);
    expect(errors).toHaveLength(1);
  });
});
