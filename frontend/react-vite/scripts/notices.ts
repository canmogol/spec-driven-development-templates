/**
 * The license notices in the built bundle. THIRD-PARTY-NOTICES.md, written from package-lock.json by
 * `python3 -I scripts/third_party_notices.py update frontend` at the project's top, is served at
 * /third-party-notices.md, and every file of third-party-licenses/ at the same path, so the notices' links work from
 * the page's origin. vite.config.ts adds them to the build; check-dist.ts checks each link has its file.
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

/** Adds the notice files to the build, at their paths in dist. */
export function noticesPlugin(root: string): Plugin {
  return {
    name: "third-party-notices",
    apply: "build",
    generateBundle() {
      for (const [fileName, source] of noticeFiles(root)) this.emitFile({ type: "asset", fileName, source });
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
