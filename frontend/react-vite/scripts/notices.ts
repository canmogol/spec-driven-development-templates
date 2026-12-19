/**
 * The license notices in the built bundle. THIRD-PARTY-NOTICES.md, written from package-lock.json by
 * `python3 -I scripts/third_party_notices.py update frontend` at the project's top, is served at
 * /third-party-notices.md, and every file of third-party-licenses/ at the same path, so the notices' links work from
 * the page's origin. vite.config.ts adds them to the build; check-dist.ts checks each link has its file.
 *
 * The list comes from package-lock.json (every package that isn't dev), so the build also checks the other way: a
 * module of the bundle from a package with no row (one installed with -D but imported by the page) fails the build.
 */
import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { join, posix, relative, sep } from "node:path";
import type { Plugin } from "vite";

export const NOTICES_FILE = "THIRD-PARTY-NOTICES.md";
export const NOTICES_PATH = "third-party-notices.md";
export const LICENSES_DIR = "third-party-licenses";

function walk(folder: string): string[] {
  return readdirSync(folder).flatMap((name) => {
    const path = join(folder, name);
    return statSync(path).isDirectory() ? walk(path) : [path];
  });
}

/** The bundle's notice files: path in dist (forward slashes) to contents. Throws when the notices are missing. */
export function noticeFiles(root: string): Map<string, Buffer> {
  const notices = join(root, NOTICES_FILE);
  if (!existsSync(notices)) {
    throw new Error(`${NOTICES_FILE} is missing; run python3 -I scripts/third_party_notices.py update frontend`);
  }
  const files = new Map<string, Buffer>([[NOTICES_PATH, readFileSync(notices)]]);
  const licenses = join(root, LICENSES_DIR);
  if (existsSync(licenses)) {
    for (const path of walk(licenses).sort()) {
      files.set(relative(root, path).split(sep).join("/"), readFileSync(path));
    }
  }
  return files;
}

/** The packages the given module ids come from: the name after the last node_modules/, with its scope. */
export function bundledPackages(ids: Iterable<string>): string[] {
  const names = new Set<string>();
  for (const id of ids) {
    const path = id.split("\\").join("/");
    const at = path.lastIndexOf("/node_modules/");
    if (at < 0) continue;
    const parts = path.slice(at + "/node_modules/".length).split("/");
    const name = parts[0]?.startsWith("@") === true ? `${parts[0]}/${parts[1] ?? ""}` : (parts[0] ?? "");
    if (name !== "") names.add(name);
  }
  return [...names].sort();
}

/** The bundled packages with no row (`` | `name` | ``) in the notices. */
export function unlistedPackages(ids: Iterable<string>, markdown: string): string[] {
  const rows = new Set([...markdown.matchAll(/^\| `([^`]+)` \|/gm)].map((m) => m[1] ?? ""));
  return bundledPackages(ids).filter((name) => !rows.has(name));
}

/** Adds the notice files to the build, at their paths in dist, and fails it for a bundled package with no row. */
export function noticesPlugin(root: string): Plugin {
  return {
    name: "third-party-notices",
    apply: "build",
    generateBundle() {
      const files = noticeFiles(root);
      const missing = unlistedPackages(this.getModuleIds(), files.get(NOTICES_PATH)?.toString() ?? "");
      if (missing.length > 0) {
        this.error(
          `the bundle has code from ${missing.join(", ")}, which ${NOTICES_FILE} doesn't list: move them to ` +
            "dependencies in package.json, then run python3 -I scripts/third_party_notices.py update frontend",
        );
      }
      for (const [fileName, source] of files) this.emitFile({ type: "asset", fileName, source });
    },
  };
}

/** The relative links of a Markdown text (`[text](path)`), without web addresses and anchors. */
export function noticeLinks(markdown: string): string[] {
  return [...markdown.matchAll(/\]\(([^()\s]+)\)/g)]
    .map((m) => m[1] ?? "")
    .filter((link) => link !== "" && !/^[a-z][a-z0-9+.-]*:/i.test(link) && !link.startsWith("#"));
}

/** Problems with the notices in a built dist folder: the file is missing, or one of its links has no file. */
export function noticesProblems(dist: string): string[] {
  const notices = join(dist, NOTICES_PATH);
  if (!existsSync(notices)) return [`no ${NOTICES_PATH}: the build didn't add the license notices`];
  const problems: string[] = [];
  for (const link of noticeLinks(readFileSync(notices, "utf8"))) {
    const target = posix.normalize(link);
    if (target.startsWith("../") || target.startsWith("/") || !existsSync(join(dist, ...target.split("/")))) {
      problems.push(`${NOTICES_PATH} links ${link}, which isn't in the bundle`);
    }
  }
  return problems;
}
