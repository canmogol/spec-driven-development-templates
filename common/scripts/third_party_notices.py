#!/usr/bin/env python3
"""License notices for what a part ships, written from its own build (spec 012).

Each part with a `PART/third-party-notices.json` (backend, frontend, cli) gets `PART/THIRD-PARTY-NOTICES.md` and
`PART/third-party-licenses/`: every runtime dependency of the part as built, with its version, license and
copyright, each package's NOTICE files whole, its other license files copied, and the text of each license used.
Test and build-only dependencies are left out. Every license must be allowed by `config/license-allowlist.json` or
by an exception, with a reason, in the part's `third-party-notices.json`.

  python3 -I scripts/third_party_notices.py update [PART...]   write the notices
  python3 -I scripts/third_party_notices.py check [PART...]    fail if they differ from the build or a license
                                                               isn't allowed

Without PART, every part that has a `third-party-notices.json`. Run it after the part's dependencies are installed
(its check.sh does): it runs the part's own tool and reads what that tool downloaded.

What each ecosystem reads:

- maven: `mvn dependency:list -DincludeScope=runtime` (./mvnw when the part has one; MVN overrides); licenses
  from each POM's `<licenses>`, following `<parent>`; copyright and NOTICE files from the jar's `META-INF`.
- go: `go list -deps -json MAIN` for each target (GOOS/GOARCH, no cgo), `go mod download -json` for a module
  folder that is missing; the license from a known-text match of the module's LICENSE file.
- cargo: `cargo metadata --format-version 1 --locked --filter-platform TARGET` for each target; normal
  dependencies only, proc-macros not followed; the `license` field (SPDX).
- npm: `package-lock.json`, packages not marked `dev`, read from `node_modules/`; the `license`
  field of each package's package.json.

`third-party-notices.json` keys: `ecosystem`; `main` (go: the main package); `targets` (go: GOOS/GOARCH; cargo:
target triples); `built-in` (rows for what the toolchain compiles in: name, version, license, copyright, and
`allow` with `why` for a license allowed for that row only); and
`exceptions`: per package (`group:artifact`, module path, crate or npm name), `license` (the license as reviewed;
the check fails when the package's own changes), `allow` (license ids allowed for this package only) and `why`;
`license` and `why` are needed, and `sha256` (of the license files reviewed) when the package's own files give no
license.

Exit codes: 0 up to date (check) or written (update), 1 out of date or a license problem, 2 bad usage.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTS = ("backend", "frontend", "cli")
CONFIG = "third-party-notices.json"
NOTICES = "THIRD-PARTY-NOTICES.md"
FILES_DIR = "third-party-licenses"
ALLOWLIST = os.path.join("config", "license-allowlist.json")
TEXTS = os.path.join("config", "license-texts")
SCRIPT = "scripts/third_party_notices.py"
CONFIG_KEYS = {"comment", "ecosystem", "main", "targets", "built-in", "exceptions"}
BUILT_IN_KEYS = ("name", "version", "license", "copyright")
ECOSYSTEMS = ("maven", "go", "cargo", "npm")
MAX_COPYRIGHTS = 3

# Capital C: license texts say "copyright notice" and "copyright license" at the start of lines.
COPYRIGHT = re.compile(r"^(?:Copyright\b|\([cC]\) ?\d|©)")
# Lines of license texts, not of the package: the SPDX and Apache templates, and the GNU licenses' own copyright.
TEMPLATE_LINE = re.compile(r"\[yyyy\]|<year>|\{yyyy\}|\bYEAR\b|<owner>|<copyright holders>|\[name of copyright owner\]"
                           r"|Free Software Foundation, Inc\.")
# A package's license, notice and copying files: LICENSE, LICENSE-MIT, LICENCE.txt, NOTICE.md, COPYING, COPYRIGHT.
LICENSE_NAME = re.compile(r"^(?:LICEN[CS]E|NOTICE|COPYING|COPYRIGHT|UNLICENSE)(?:[-._].*)?$", re.IGNORECASE)
NOTICE_NAME = re.compile(r"^(?:.*/)?NOTICE(?:\.txt|\.md)?$", re.IGNORECASE)
# The files a Go module's license is read from; NOTICE and COPYRIGHT files say who, not which license.
GO_LICENSE = re.compile(r"^(?:LICEN[CS]E|COPYING)(?:[-._].*)?$", re.IGNORECASE)
# In a jar: the artifact's own files (META-INF/LICENSE, META-INF/x/NOTICE.txt) and any other license-like file.
JAR_OWN = re.compile(r"^META-INF/(?:[^/]+/)?(LICENSE|NOTICE)(?:\.txt|\.md)?$", re.IGNORECASE)
JAR_NOTICE = re.compile(r"^META-INF/(?:[^/]+/)?NOTICE(?:\.txt|\.md)?$", re.IGNORECASE)
JAR_FILE = re.compile(r"^META-INF/(?!.*\.class$)(?:.*/)?[^/]*(?:LICEN[CS]E|NOTICE|COPYING)[^/]*(?:/.+)?$",
                      re.IGNORECASE)
MAVEN_LINE = re.compile(r"^\s+([^:\s]+):([^:\s]+):([^:\s]+)(?::([^:\s]+))?:([^:\s]+):(compile|runtime|system):(\S+?)"
                        r"(?: \(optional\))?(?: -- module \S+(?: \[auto\])?)?\s*$")
MAVEN_RESOLVED = "The following files have been resolved:"
SAFE = re.compile(r"[^A-Za-z0-9._+~@-]")
SPDX_TOKEN = re.compile(r"\s*(\(|\)|[A-Za-z0-9.+:-]+)")


class NoticeError(Exception):
    pass


# --- license expressions ---------------------------------------------------------------------------------------

def parse_expression(text):
    """An SPDX license expression as a tree: ("id", "MIT"), ("and", [...]), ("or", [...]). `WITH` binds an exception
    to its license as one id ("GPL-2.0-only WITH Classpath-exception-2.0"); cargo's old `A/B` means `A OR B`."""
    tokens, pos = [], 0
    text = text.replace("/", " OR ")
    while pos < len(text):
        m = SPDX_TOKEN.match(text, pos)
        if not m:
            if text[pos:].strip() == "":
                break
            raise NoticeError(f"can't read the license expression {text!r}")
        tokens.append(m.group(1))
        pos = m.end()
    if not tokens:
        raise NoticeError("an empty license expression")
    at = [0]

    def peek():
        return tokens[at[0]] if at[0] < len(tokens) else None

    def take():
        at[0] += 1
        return tokens[at[0] - 1]

    def term():
        tok = take() if peek() is not None else None
        if tok == "(":
            node = either()
            if peek() != ")":
                raise NoticeError(f"unbalanced parentheses in {text!r}")
            take()
            return node
        if tok is None or tok in (")", "AND", "OR", "WITH"):
            raise NoticeError(f"can't read the license expression {text!r}")
        if peek() == "WITH":
            take()
            exc = take() if peek() not in (None, "(", ")", "AND", "OR", "WITH") else None
            if exc is None:
                raise NoticeError(f"WITH needs an exception in {text!r}")
            return ("id", f"{tok} WITH {exc}")
        return ("id", tok)

    def both():
        items = [term()]
        while peek() == "AND":
            take()
            items.append(term())
        return items[0] if len(items) == 1 else ("and", items)

    def either():
        items = [both()]
        while peek() == "OR":
            take()
            items.append(both())
        return items[0] if len(items) == 1 else ("or", items)

    tree = either()
    if peek() is not None:
        raise NoticeError(f"can't read the license expression {text!r}")
    return tree


def choose(tree, allowed):
    """The ids a package is taken under: every one of an AND, the first allowed choice of an OR. None when no
    choice is allowed."""
    kind, value = tree
    if kind == "id":
        return [value] if value in allowed else None
    if kind == "and":
        out = []
        for item in value:
            got = choose(item, allowed)
            if got is None:
                return None
            out += [i for i in got if i not in out]
        return out
    for item in value:
        got = choose(item, allowed)
        if got is not None:
            return got
    return None


def text_ids(license_id):
    """The text files a chosen id needs: a license and its exception are two texts."""
    return [part.strip() for part in license_id.split(" WITH ")]


# --- known license texts -----------------------------------------------------------------------------------------

# A copyright statement's start: "Copyright (c) 2011-2013," "(c) 2011" or "©", up to its holder.
STATEMENT = re.compile(r"(?i)(?:copyright\b\s*(?:\(c\)|©)?|\(c\)|©)[\s\d,\-\u2013]*(?:present\b)?[\s,]*")
# Another statement later on the line ("Portions Copyright (C) 2011 ..."): at most three words before it, and a
# (c), © or year after the word, so "a copyright license" is not one.
ANOTHER = re.compile(r"(?i)^(?:\S+\s+){0,3}?(copyright\s*(?:\(c\)|©|\d).*)$")
# The end of a holder's sentence: "." or ";" and a space, but not after an initial ("J.") or "Inc." and its kind.
HOLDER_END = re.compile(r"(?<!\b[A-Z])(?<!\bInc)(?<!\bLtd)(?<!\bCo)(?<!\bCorp)(?<!\bLLC)[.;]\s+(?=\S)")
RESERVED = re.compile(r"(?i)^all rights reserved\.?$")


def words_of(text):
    return " ".join(re.sub(r"[^a-z0-9]+", " ", text.lower().replace("&", " and ")).split())


def parse_copyright(line):
    """(holders, rest) of a copyright line: the names it gives, and what follows them that is neither a name nor
    "All rights reserved." (license text, kept)."""
    holders = []
    while True:
        m = STATEMENT.match(line)
        after = line[m.end():] if m else line
        end = HOLDER_END.search(after)
        holder = (after[:end.start()] if end else after).strip(" .,;")
        rest = after[end.end():].strip() if end else ""
        if words_of(holder):
            holders.append(words_of(holder))
        if not rest or RESERVED.match(rest):
            return holders, ""
        more = ANOTHER.match(rest)
        if not more:
            return holders, rest
        line = more.group(1)


def read_license(text):
    """(words, holders) of a license file: lower case words, one space apart, and the holders its copyright lines
    name. Before the body (its first line of five words or more) copyright and "all rights reserved" lines are
    dropped, up to the end of their holders; after it every line counts as text."""
    kept, holders, body = [], [], False
    for line in text.replace("\r\n", "\n").split("\n"):
        s = line.strip().lstrip("*#/-").strip()
        if COPYRIGHT.match(s):
            names, rest = parse_copyright(s)
            holders += names
            if not body:
                s = rest
        elif not body and RESERVED.match(s):
            s = ""
        if not body and len(s.split()) >= 5:
            body = True
        kept.append(s)
    return words_of(" ".join(kept)), holders


def normalize(text):
    return read_license(text)[0]


def one_of(phrases):
    """A regex for exactly one of the phrases (as words), longest first."""
    opts = sorted({words_of(p) for p in phrases if words_of(p)}, key=lambda p: (-len(p), p))
    return "(?:" + "|".join(re.escape(p) for p in opts) + ")"


# The names a template leaves open, as the licenses word them; a holder of the same file may stand in for them.
LIABLE = ("the authors or copyright holders", "the author or copyright holders", "the authors or copyright holder",
          "the copyright holders", "the copyright holder", "the authors", "the author")
PROVIDED_BY = ("the copyright holders and contributors", "the copyright holder and contributors",
               "the regents and contributors", "the authors and contributors", "the author and contributors",
               "the copyright holders", "the copyright holder", "the authors", "the author")
NO_EVENT = ("the copyright owner or contributors", "the copyright holder or contributors",
            "the copyright holders or contributors", "the regents or contributors", "the authors or contributors",
            "the author or contributors", "the copyright owner", "the copyright holder", "the copyright holders",
            "the authors", "the author")
# Go's own BSD license names Google; projects derived from Go keep it with their own holders.
NAMED = ("the copyright holder", "the copyright holders", "the copyright owner", "the university", "google inc",
         "google llc")
NAMES_OF = ("its contributors", "their contributors", "the contributors")


def holes(holders):
    return {
        "<LIABLE>": one_of([*LIABLE, *holders]),
        "<BY>": one_of([*PROVIDED_BY, *holders, *(h + " and contributors" for h in holders)]),
        "<EVENT>": one_of([*NO_EVENT, *holders, *(h + " or contributors" for h in holders)]),
        "<NAMED>": one_of([*NAMED, *holders]) + r"(?: nor the names of " + one_of(NAMES_OF) + ")?",
    }


# Optional bullets and clause numbers before a clause: "1.", "(a)", "*" are gone after normalize but numbers stay.
NUM = r"(?: (?:\d|[a-c]))?"
TEMPLATES = {
    "MIT": (r" (?:the )?(?:mit license )?(?:mit )?(?:expat )?"
            r"permission is hereby granted free of charge to any person obtaining a copy of this software and"
            r" associated documentation files the software to deal in the software without restriction including"
            r" without limitation the rights to use copy modify merge publish distribute sublicense and or sell"
            r" copies of the software and to permit persons to whom the software is furnished to do so subject to"
            r" the following conditions the above copyright notice and this permission notice shall be included in"
            r" all copies or substantial portions of the software the software is provided as is without warranty"
            r" of any kind express or implied including but not limited to the warranties of merchantability"
            r" fitness for a particular purpose and noninfringement in no event shall <LIABLE>"
            r" be liable for any claim damages or other liability whether in an action of contract tort or"
            r" otherwise arising from out of or in connection with the software or the use or other dealings in"
            r" the software"),
    "ISC": (r" (?:isc license )?(?:isc )?"
            r"permission to use copy modify and or distribute this software for any purpose with or without fee"
            r" is hereby granted provided that the above copyright notice and this permission notice appear in all"
            r" copies the software is provided as is and the author disclaims all warranties with regard to this"
            r" software including all implied warranties of merchantability and fitness in no event shall the"
            r" author be liable for any special direct indirect or consequential damages or any damages whatsoever"
            r" resulting from loss of use data or profits whether in an action of contract negligence or other"
            r" tortious action arising out of or in connection with the use or performance of this software"),
    "0BSD": (r" (?:bsd zero clause license )?(?:zero clause bsd )?"
             r"permission to use copy modify and or distribute this software for any purpose with or without fee"
             r" is hereby granted the software is provided as is and the author disclaims all warranties with"
             r" regard to this software including all implied warranties of merchantability and fitness in no"
             r" event shall the author be liable for any special direct indirect or consequential damages or any"
             r" damages whatsoever resulting from loss of use data or profits whether in an action of contract"
             r" negligence or other tortious action arising out of or in connection with the use or performance of"
             r" this software"),
}
_BSD_HEAD = (r" (?:bsd (?:2|3) clause license )?(?:the (?:2|3) clause bsd license )?"
             r"redistribution and use in source and binary forms with or without modification are permitted"
             r" provided that the following conditions are met" + NUM +
             r" redistributions of source code must retain the above copyright notice this list of conditions and"
             r" the following disclaimer" + NUM +
             r" redistributions in binary form must reproduce the above copyright notice this list of conditions"
             r" and the following disclaimer in the documentation and or other materials provided with the"
             r" distribution")
_BSD_TAIL = (r" this software is provided by <BY> as is and any express or implied warranties including but"
             r" not limited to the implied warranties of merchantability and fitness for a particular purpose are"
             r" disclaimed in no event shall <EVENT> be liable for any direct indirect incidental special"
             r" exemplary or consequential damages including but not limited to procurement of substitute goods or"
             r" services loss of use data or profits or business interruption however caused and on any theory of"
             r" liability whether in contract strict liability or tort including negligence or otherwise arising in"
             r" any way out of the use of this software even if advised of the possibility of such damage")
TEMPLATES["BSD-2-Clause"] = _BSD_HEAD + _BSD_TAIL
TEMPLATES["BSD-3-Clause"] = (_BSD_HEAD + NUM + r" neither the name of <NAMED> may be used to endorse or"
                             r" promote products derived from this software without specific prior written"
                             r" permission" + _BSD_TAIL)
# Apache-2.0's terms, from section 1 to the end of section 9, and its appendix, read from the license text in
# config/license-texts.
APACHE_START = "terms and conditions for use reproduction and distribution"
APACHE_END = "of your accepting any such warranty or additional liability"
APACHE_APPENDIX = "end of terms and conditions"


def apache_terms(texts_dir):
    """(terms, appendix) of the Apache-2.0 text, normalized; None without the text."""
    path = os.path.join(texts_dir, "Apache-2.0.txt")
    if not os.path.isfile(path):
        return None
    words = normalize(read(path))
    start, end = words.find(APACHE_START), words.find(APACHE_END)
    if start < 0 or end < start:
        return None
    return words[start:end + len(APACHE_END)], words[end + len(APACHE_END):].strip()


def known_license(text, texts_dir):
    """The SPDX id of a license file's text, when it is one of the known texts whole; else None. Where a template
    leaves a name open, only its own phrases or a holder from the file's copyright lines fit."""
    words, holders = read_license(text)
    words = " " + words
    fill = holes(holders)
    for spdx, pattern in TEMPLATES.items():
        for token, regex in fill.items():
            pattern = pattern.replace(token, regex)
        if re.fullmatch(pattern, words):
            return spdx
    apache = apache_terms(texts_dir)
    if apache:
        terms, appendix = apache
        head = r" (?:apache license )?(?:version 2 0 )?(?:january 2004 )?(?:https? www apache org licenses )?"
        # After section 9: nothing, the end line, or the end line and the appendix as the license has it, its
        # sample copyright line filled in with one or more of the file's own copyright lines.
        before, _, after = appendix[len(APACHE_APPENDIX):].strip().partition("copyright yyyy name of copyright owner ")
        # "(c)" is the word c once normalized; © is gone; the year may be missing.
        lines = r"(?:copyright(?: c)?(?: \d+| present)* " + one_of([*holders, "yyyy name of copyright owner"]) + " )+"
        rest = re.escape(before) + lines + re.escape(after) if after else re.escape(before)
        tail = rf"(?: {re.escape(APACHE_APPENDIX)}(?: {rest})?)?"
        if re.fullmatch(head + re.escape(terms) + tail, words):
            return "Apache-2.0"
    return None


# --- common pieces ------------------------------------------------------------------------------------------------

def read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read().replace("\r\n", "\n")


def run(cmd, cwd, env=None):
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=False, env=env)
    if proc.returncode != 0:
        raise NoticeError(f"`{' '.join(cmd)}` failed in {cwd}:\n{proc.stdout}{proc.stderr}")
    return proc.stdout


def package_files(folder, extra=()):
    """({name: bytes}, [reasons]) for the license, notice and copying files at the top of a package folder, and
    `extra` paths (cargo's license-file). A link, or a path that leads out of the folder, is never followed or
    copied: it counts as no license file, and the reason is returned for the package's notice of what is unknown."""
    files, skipped = {}, []
    if not os.path.isdir(folder):
        return files, skipped
    real = os.path.realpath(folder)
    names = [n for n in sorted(os.listdir(folder)) if LICENSE_NAME.match(n)]
    for name in [*names, *extra]:
        path = os.path.join(folder, name)
        rel = os.path.relpath(os.path.normpath(path), folder).replace(os.sep, "/")
        if os.path.islink(path):
            skipped.append(f"{name} is a link, not followed")
        elif rel.startswith("../") or os.path.commonpath([real, os.path.realpath(path)]) != real:
            skipped.append(f"{name} is outside the package")
        elif os.path.isfile(path):
            with open(path, "rb") as f:
                files[rel] = f.read()
    return files, skipped


def unknown_reason(reason, skipped):
    return "; ".join([reason, *skipped])


def text_of(data):
    """A file's bytes as text, for the Markdown and the checks; the copy keeps the bytes."""
    return data.decode("utf-8", errors="replace").replace("\r\n", "\n") if isinstance(data, bytes) else data


def files_sha256(files):
    """One SHA-256 over a package's license files, names and bytes in name order."""
    h = hashlib.sha256()
    for name in sorted(files):
        data = files[name] if isinstance(files[name], bytes) else files[name].encode()
        h.update(name.encode() + b"\0" + str(len(data)).encode() + b"\0" + data)
    return h.hexdigest()


def copyrights(files, own=None):
    """Copyright lines from the package's own files, in order, without template lines."""
    lines = []
    for name in sorted(files):
        if own is not None and not own.match(name):
            continue
        for line in text_of(files[name]).splitlines():
            line = " ".join(line.split())
            if COPYRIGHT.match(line) and not TEMPLATE_LINE.search(line) and line not in lines:
                lines.append(line)
    return lines


EMAIL = re.compile(r"\s*<[^<>\s]+@[^<>\s]+>")


def package(ident, version, declared, files, holder="", holder_from="", notices=NOTICE_NAME, own=None,
            shown=None, unknown=""):
    # Names from metadata lose their email addresses ("Ada <ada@example.org>"); the package's files stay unchanged.
    holder = ", ".join(n for n in (EMAIL.sub("", h).strip() for h in holder.split(", ")) if n)
    files = {k: v.encode() if isinstance(v, str) else v for k, v in files.items()}
    return {"ident": ident, "version": version, "declared": declared, "files": files, "holder": holder,
            "holder_from": holder_from, "notices": notices, "own": own, "shown": shown, "unknown": unknown}


# --- maven ----------------------------------------------------------------------------------------------------------

def parse_maven_list(text):
    """Artifacts in the dependency plugin's list output: (group, artifact, classifier, version, path), pom-only ones
    out. The list is the indented lines under its one header; a missing header or any other line fails, so a changed
    format can't give an empty list."""
    found, seen_header, inside = [], False, False
    for line in text.splitlines():
        if not line.strip():
            inside = False
            continue
        if line.strip() == MAVEN_RESOLVED and not seen_header:
            seen_header = inside = True
            continue
        if not inside or not line.startswith(" "):
            raise NoticeError(f"a line outside the dependency list's block: {line.strip()!r}")
        if line.strip() == "none":
            continue
        m = MAVEN_LINE.match(line)
        if not m:
            raise NoticeError(f"can't read this line of the dependency list: {line.strip()!r}")
        group, artifact, kind, classifier, version, _scope, path = m.groups()
        if kind != "pom":
            found.append((group, artifact, classifier or "", version, path))
    if not seen_header:
        raise NoticeError(f"the dependency list has no {MAVEN_RESOLVED!r} line; its format changed")
    return found


def pom_runtime_dependencies(part_dir):
    """The dependencies the part's pom.xml declares with a scope that ships (compile, runtime or none given)."""
    path = os.path.join(part_dir, "pom.xml")
    if not os.path.isfile(path):
        return []
    pom = _strip(ET.parse(path).getroot())
    return [_text(d, "artifactId") for d in pom.findall("dependencies/dependency")
            if _text(d, "scope") in ("", "compile", "runtime") and _text(d, "optional") != "true"]


def boot_jar(part_dir):
    """Spring Boot's repackaged jar: the jar beside the one target/*.jar.original (the plain jar the plugin keeps),
    whatever its version or finalName. None when nothing was packaged, or the part doesn't use the Boot plugin; a
    Boot build that packaged a jar but left no single .original fails, so the check is never skipped unseen."""
    target = os.path.join(part_dir, "target")
    names = sorted(os.listdir(target)) if os.path.isdir(target) else []
    originals = [n for n in names if n.endswith(".jar.original")]
    if len(originals) > 1:
        raise NoticeError(f"{target} has more than one .jar.original ({', '.join(originals)}); clean the build")
    jar = os.path.join(target, originals[0][:-len(".original")]) if originals else None
    if jar is not None and os.path.isfile(jar):
        return jar
    pom_path = os.path.join(part_dir, "pom.xml")
    boot = os.path.isfile(pom_path) and any(
        _text(pl, "artifactId") == "spring-boot-maven-plugin"
        for pl in _strip(ET.parse(pom_path).getroot()).findall("build/plugins/plugin"))
    if boot and (jar is not None or any(n.endswith(".jar") for n in names)):
        raise NoticeError(f"{target}: the build packaged a jar but there is no Spring Boot jar beside a "
                          ".jar.original, so the jars it ships can't be checked; run the package again")
    return None


def boot_jar_extras(part_dir, listed):
    """Jars in the Boot jar's BOOT-INF/lib that the list doesn't have, such as the tools jar the plugin adds itself."""
    jar = boot_jar(part_dir)
    if jar is None:
        return []
    with zipfile.ZipFile(jar) as z:
        return [f"{os.path.basename(jar)}: {e[len('BOOT-INF/lib/'):]}" for e in sorted(z.namelist())
                if e.startswith("BOOT-INF/lib/") and e.endswith(".jar") and e[len("BOOT-INF/lib/"):] not in listed]


def _strip(tree):
    for el in tree.iter():
        if isinstance(el.tag, str) and "}" in el.tag:
            el.tag = el.tag.split("}", 1)[1]
    return tree


def _text(el, path):
    found = el.find(path)
    return found.text.strip() if found is not None and found.text else ""


def pom_path(repo, group, artifact, version):
    return os.path.join(repo, *group.split("."), artifact, version, f"{artifact}-{version}.pom")


def repo_of(jar, group):
    """The local repository a jar lies in: above group/artifact/version/file."""
    up = jar
    for _ in range(len(group.split(".")) + 3):
        up = os.path.dirname(up)
    return up


def pom_info(repo, group, artifact, version):
    """Licenses [(name, url)] and the copyright holder from the POM, following its parents for what it doesn't say."""
    licenses, holder = None, ""
    coords, seen = (group, artifact, version), set()
    while coords and coords not in seen:
        seen.add(coords)
        path = pom_path(repo, *coords)
        if not os.path.exists(path):
            raise NoticeError(f"no POM for {':'.join(coords)} at {path}; resolve the build first")
        pom = _strip(ET.parse(path).getroot())
        if licenses is None:
            found = [(_text(lic, "name"), _text(lic, "url")) for lic in pom.findall("licenses/license")]
            if found:
                licenses = found
        if not holder:
            holder = _text(pom, "organization/name")
        if not holder:
            orgs = [_text(d, "organization") or _text(d, "name") for d in pom.findall("developers/developer")]
            holder = ", ".join(dict.fromkeys(o for o in orgs if o))
        parent = pom.find("parent")
        coords = (_text(parent, "groupId"), _text(parent, "artifactId"), _text(parent, "version")) \
            if parent is not None else None
        if licenses is not None and holder:
            break
    return licenses or [], holder


def jar_files(jar):
    files = {}
    if not jar.endswith(".jar") or not os.path.exists(jar):
        return files
    with zipfile.ZipFile(jar) as z:
        for info in z.infolist():
            if not info.is_dir() and JAR_FILE.match(info.filename):
                files[info.filename] = z.read(info)
    return files


def maven_names(licenses, names, ident):
    """SPDX ids for a POM's license names (every one must be allowed, as for an AND) and their display."""
    ids, shown = [], []
    for name, url in licenses:
        spdx = names.get(name.casefold())
        if isinstance(spdx, dict):
            # A name that means more than one license ("The BSD License") is told apart by its URL.
            spdx = spdx.get(url)
        if spdx is None:
            raise NoticeError(f"{ident}: license {name!r} ({url or 'no URL'}) isn't mapped to an SPDX id in "
                              f"{ALLOWLIST}; check it, then map it there")
        ids.append(spdx)
        shown.append(f"[{spdx}]({url})" if url.startswith(("https://", "http://")) else spdx)
    return ids, shown


def read_maven(part_dir, settings, names):
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "list.txt")
        mvn = os.environ.get("MVN") or ("./mvnw" if os.path.isfile(os.path.join(part_dir, "mvnw")) else "mvn")
        # MAVEN_ARGS could add profiles or goals that change what is listed.
        env = {k: v for k, v in os.environ.items() if k != "MAVEN_ARGS"}
        run([mvn, "-B", "-q", "dependency:list", "-DincludeScope=runtime", "-DoutputAbsoluteArtifactFilename=true",
             "-DappendOutput=false", f"-DoutputFile={out}"], part_dir, env)
        if not os.path.isfile(out):
            raise NoticeError(f"`{mvn} dependency:list` wrote no list in {part_dir}")
        text = read(out)
    artifacts = sorted(set(parse_maven_list(text)))
    if not artifacts and pom_runtime_dependencies(part_dir):
        raise NoticeError(f"`{mvn} dependency:list` listed no runtime artifacts, but {part_dir}/pom.xml declares "
                          "runtime dependencies")
    extras = boot_jar_extras(part_dir, {os.path.basename(a[-1]) for a in artifacts})
    if extras:
        raise NoticeError(f"the built jar ships jars the dependency list doesn't have: {', '.join(extras)}; leave "
                          f"them out of the jar or add a built-in row for them in {CONFIG}")
    pkgs = []
    for group, artifact, classifier, version, path in artifacts:
        ident = f"{group}:{artifact}" + (f":{classifier}" if classifier else "")
        licenses, holder = pom_info(repo_of(path, group), group, artifact, version)
        declared, shown, unknown = None, None, ""
        if licenses:
            ids, shown_list = maven_names(licenses, names, ident)
            declared = " AND ".join(dict.fromkeys(ids))
            shown = ", ".join(shown_list)
        else:
            unknown = "its POM names no license"
        pkgs.append(package(ident, version, declared, jar_files(path), holder, "the POM", JAR_NOTICE, JAR_OWN,
                            shown, unknown))
    return pkgs


# --- go -------------------------------------------------------------------------------------------------------------

def json_stream(text):
    dec, pos, out = json.JSONDecoder(), 0, []
    while True:
        while pos < len(text) and text[pos].isspace():
            pos += 1
        if pos >= len(text):
            return out
        obj, pos = dec.raw_decode(text, pos)
        out.append(obj)


def go_modules(listing):
    """{(path, version): folder} of the modules a `go list -deps -json` output links, the main module out."""
    mods = {}
    for pkg in json_stream(listing):
        mod = pkg.get("Module")
        if pkg.get("Standard") or not mod or mod.get("Main"):
            continue
        mod = mod.get("Replace") or mod
        if not mod.get("Version"):
            raise NoticeError(f"{mod.get('Path')} is replaced by a local folder; list it in an exception")
        mods[(mod["Path"], mod["Version"])] = mod.get("Dir", "")
    return mods


def go_env(environ, goos, goarch):
    """Go's settings for the list: the target, no cgo, the module's own go.mod (no go.work above it) and none of the
    caller's GOFLAGS (tags or -mod=mod would change what is listed)."""
    env = dict(environ, GOWORK="off", GOFLAGS="-mod=readonly", CGO_ENABLED="0")
    if goos:
        env.update(GOOS=goos, GOARCH=goarch)
    return env


def read_go(part_dir, settings, texts_dir):
    main = settings.get("main", ".")
    targets = settings.get("targets") or ["linux/amd64"]
    mods = {}
    for target in targets:
        goos, _, goarch = target.partition("/")
        env = go_env(os.environ, goos, goarch)
        mods.update(go_modules(run(["go", "list", "-deps", "-json=ImportPath,Standard,Module", main],
                                   part_dir, env)))
    pkgs = []
    for (path, version), folder in sorted(mods.items()):
        if not folder or not os.path.isdir(folder):
            info = json.loads(run(["go", "mod", "download", "-json", f"{path}@{version}"], part_dir,
                                  go_env(os.environ, "", "")))
            folder = info.get("Dir", "")
        files, skipped = package_files(folder)
        ids, unknown = [], ""
        for name, text in sorted(files.items()):
            if not GO_LICENSE.match(name):
                continue
            spdx = known_license(text_of(text), texts_dir)
            if spdx is None:
                unknown = f"its {name} isn't a license text this script knows"
                ids = []
                break
            if spdx not in ids:
                ids.append(spdx)
        if not ids and not unknown:
            unknown = unknown_reason("it has no LICENSE file", skipped)
        pkgs.append(package(path, version, " AND ".join(ids) or None, files, unknown=unknown))
    return pkgs


# --- cargo ----------------------------------------------------------------------------------------------------------

def cargo_shipped(meta):
    """Package ids reached from the workspace through normal dependencies; proc-macros run in the compiler and
    aren't followed."""
    nodes = {n["id"]: n for n in meta["resolve"]["nodes"]}
    pkgs = {p["id"]: p for p in meta["packages"]}
    members = set(meta["workspace_members"])
    seen, todo = set(), list(members)
    while todo:
        node = nodes.get(todo.pop())
        if node is None:
            continue
        for dep in node.get("deps", []):
            if not any(k.get("kind") is None for k in dep.get("dep_kinds", [])):
                continue
            target = pkgs[dep["pkg"]]
            if any("proc-macro" in t.get("kind", []) for t in target.get("targets", [])):
                continue
            if dep["pkg"] not in seen and dep["pkg"] not in members:
                seen.add(dep["pkg"])
                todo.append(dep["pkg"])
    return [pkgs[i] for i in seen]


# Cargo's settings that only say where things are or how to fetch them; any other CARGO_* (build target, features,
# resolver) and the Rust flags, which can change cfg, are left out.
CARGO_KEEP = re.compile(r"^CARGO_(?:HOME|NET_.*|HTTP_.*|REGISTRIES_.*|REGISTRY_.*)$")


def cargo_env(environ):
    return {k: v for k, v in environ.items()
            if not (k.startswith("CARGO_") and not CARGO_KEEP.match(k)) and k not in ("RUSTFLAGS", "RUSTC_WRAPPER")}


def read_cargo(part_dir, settings):
    targets = settings.get("targets") or [None]
    found = {}
    for target in targets:
        cmd = ["cargo", "metadata", "--format-version", "1", "--locked"]
        if target:
            cmd += ["--filter-platform", target]
        for p in cargo_shipped(json.loads(run(cmd, part_dir, cargo_env(os.environ)))):
            found[(p["name"], p["version"])] = p
    pkgs = []
    for (name, version), p in sorted(found.items()):
        folder = os.path.dirname(p["manifest_path"])
        extra = [p["license_file"]] if p.get("license_file") else []
        files, skipped = package_files(folder, extra)
        declared = p.get("license") or None
        unknown = "" if declared else unknown_reason(
            "its license is only in " + extra[0] if extra else "it names no license", skipped)
        pkgs.append(package(name, version, declared, files, ", ".join(p.get("authors") or []), "Cargo.toml",
                            unknown=unknown))
    return pkgs


# --- npm ------------------------------------------------------------------------------------------------------------

def npm_license(meta):
    lic = meta.get("license")
    if isinstance(lic, dict):
        lic = lic.get("type")
    if not lic and isinstance(meta.get("licenses"), list):
        types = [x.get("type") if isinstance(x, dict) else x for x in meta["licenses"]]
        lic = " OR ".join(t for t in types if t)
    return lic or None


def npm_holder(meta):
    author = meta.get("author")
    if isinstance(author, dict):
        author = author.get("name")
    return author if isinstance(author, str) else ""


def read_npm(part_dir, settings):
    lock_path = os.path.join(part_dir, "package-lock.json")
    if not os.path.isfile(lock_path):
        raise NoticeError(f"{lock_path} is missing")
    with open(lock_path, encoding="utf-8") as f:
        lock = json.load(f)
    if "packages" not in lock:
        raise NoticeError(f"{lock_path} has no packages (lockfileVersion 2 or newer is needed)")
    found = {}
    for key, entry in lock["packages"].items():
        # devOptional packages stay with `npm ci --omit=dev`, so they ship; only `dev` ones don't.
        if not key or entry.get("dev") or entry.get("link") or "node_modules/" not in key:
            continue
        name = key.rsplit("node_modules/", 1)[1]
        folder = os.path.join(part_dir, *key.split("/"))
        manifest = os.path.join(folder, "package.json")
        if not os.path.isfile(manifest):
            raise NoticeError(f"{key} isn't installed; run npm ci in {part_dir} first")
        with open(manifest, encoding="utf-8") as f:
            meta = json.load(f)
        version = meta.get("version") or entry.get("version", "")
        found[(name, version)] = (folder, meta, entry)
    pkgs = []
    for (name, version), (folder, meta, entry) in sorted(found.items()):
        declared = npm_license(meta) or entry.get("license") or None
        files, skipped = package_files(folder)
        pkgs.append(package(name, version, declared, files, npm_holder(meta), "package.json",
                            unknown="" if declared else unknown_reason("its package.json names no license", skipped)))
    return pkgs


# --- the notices ----------------------------------------------------------------------------------------------------

def load_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        raise NoticeError(f"can't read {path}: {e}") from e


def load_allowlist(root):
    data = load_json(os.path.join(root, ALLOWLIST))
    allowed = data.get("allowed")
    if not isinstance(allowed, list) or not all(isinstance(a, str) for a in allowed):
        raise NoticeError(f"{ALLOWLIST}: `allowed` must be a list of SPDX ids")
    names = {k.casefold(): v for k, v in (data.get("names") or {}).items()}
    return set(allowed), names


def load_settings(root, part):
    path = os.path.join(root, part, CONFIG)
    settings = load_json(path)
    unknown = set(settings) - CONFIG_KEYS
    if unknown:
        raise NoticeError(f"{part}/{CONFIG}: unknown keys {', '.join(sorted(unknown))}")
    if settings.get("ecosystem") not in ECOSYSTEMS:
        raise NoticeError(f"{part}/{CONFIG}: ecosystem must be one of {', '.join(ECOSYSTEMS)}")
    for name, exc in (settings.get("exceptions") or {}).items():
        if not isinstance(exc, dict) or not str(exc.get("why", "")).strip():
            raise NoticeError(f"{part}/{CONFIG}: the exception for {name} needs a `why`")
        if set(exc) - {"license", "allow", "why", "sha256"}:
            raise NoticeError(f"{part}/{CONFIG}: the exception for {name} has unknown keys")
        if not str(exc.get("license", "")).strip():
            raise NoticeError(f"{part}/{CONFIG}: the exception for {name} needs the `license` it was reviewed for")
    for row in settings.get("built-in") or []:
        if not {"name", "version", "license", "copyright"} <= set(row) <= {*BUILT_IN_KEYS, "allow", "why"}:
            raise NoticeError(f"{part}/{CONFIG}: a built-in row has name, version, license and copyright, and"
                              " allow with why for a license allowed for it only")
        if "allow" in row and not str(row.get("why", "")).strip():
            raise NoticeError(f"{part}/{CONFIG}: the built-in row {row['name']!r} allows a license without a why")
    return settings


def cell(text):
    return (str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("|", "\\|")
            .replace("\n", " "))


def fence(text):
    runs = [len(r) for r in re.findall(r"`+|~+", text)]
    return "~" * max(4, max(runs, default=0) + 1)


def safe_path(*parts):
    """A relative path from untrusted names: each component made of safe characters, never `.` or `..`."""
    out = []
    for part in parts:
        for comp in part.replace("\\", "/").split("/"):
            comp = SAFE.sub("_", comp)
            if comp in ("", ".", ".."):
                comp = comp.replace(".", "_") or "_"
            out.append(comp)
    return "/".join(out)


def license_of(pkg, allowed, exceptions, part):
    """The ids the package is taken under, checking the allowlist and its exception."""
    ident = pkg["ident"]
    exc = exceptions.get(ident)
    declared = pkg["declared"]
    if exc is not None:
        if declared is not None and declared != exc["license"]:
            raise NoticeError(f"{part}: {ident} {pkg['version']} now says {declared!r}, but its exception in "
                              f"{part}/{CONFIG} was reviewed for {exc['license']!r}; check it again")
        if declared is None:
            # Nothing to compare the reviewed license with: the files it was read from are the record instead.
            digest = files_sha256(pkg["files"])
            if "sha256" not in exc:
                raise NoticeError(f"{part}: the exception for {ident} gives its license, so it records the files it "
                                  f'was reviewed for: add "sha256": "{digest}" in {part}/{CONFIG}')
            if exc["sha256"] != digest:
                raise NoticeError(f"{part}: {ident} {pkg['version']}: its license files changed since its exception "
                                  f"was reviewed (now {digest}); check them again, then update its sha256")
        declared = exc["license"]
    if declared is None:
        raise NoticeError(f"{part}: {ident} {pkg['version']}: {pkg['unknown']}; check its license by hand and add "
                          f"an exception with `license` and `why` in {part}/{CONFIG}")
    ok = allowed | set((exc or {}).get("allow", []))
    chosen = choose(parse_expression(declared), ok)
    if chosen is None:
        raise NoticeError(f"{part}: {ident} {pkg['version']} is under {declared}, which {ALLOWLIST} doesn't allow; "
                          f"a person checks it, then adds the license there or an exception in {part}/{CONFIG}")
    return declared, chosen


def build(part, pkgs, settings, allowed, texts_dir):
    """The Markdown file and {path relative to the part: bytes} of third-party-licenses/."""
    exceptions = settings.get("exceptions") or {}
    unused = set(exceptions) - {p["ident"] for p in pkgs}
    if unused:
        raise NoticeError(f"{part}/{CONFIG}: exceptions for packages the part no longer has: "
                          f"{', '.join(sorted(unused))}; remove them")
    rows, notices, bundled, used, files = [], [], [], set(), {}

    names = {}  # every path and folder written, case folded, to its spelling and whether it is a folder

    def add_file(rel, data):
        # macOS's file system takes names that differ only in case for one: a file and a folder, or two folders.
        parts = rel.split("/")
        for i in range(1, len(parts) + 1):
            path, folder = "/".join(parts[:i]), i < len(parts)
            have = names.get(path.casefold())
            if have is not None and (have != (path, folder) or not folder):
                raise NoticeError(f"{part}: {rel} and {have[0]} differ only in case, or a file and a folder share "
                                  "a name; rename one in the script")
            names[path.casefold()] = (path, folder)
        files[rel] = data

    for pkg in sorted(pkgs, key=lambda p: (p["ident"], p["version"])):
        declared, chosen = license_of(pkg, allowed, exceptions, part)
        used.update(i for c in chosen for i in text_ids(c))
        lines = copyrights(pkg["files"], pkg["own"])
        if len(lines) > MAX_COPYRIGHTS:
            lines = [*lines[:MAX_COPYRIGHTS], "more in its files below"]
        if lines:
            who = "; ".join(lines)
        elif pkg["holder"]:
            who = f"{pkg['holder']} (named in {pkg['holder_from']})"
        else:
            who = "not stated"
        shown = pkg["shown"] or cell(declared)
        rows.append(f"| `{pkg['ident']}` | {cell(pkg['version'])} | {shown} | {cell(who)} |")
        for name in sorted(pkg["files"]):
            data = pkg["files"][name]
            if pkg["notices"].match(name):
                text = text_of(data)
                f = fence(text)
                notices.append(f"### `{pkg['ident']}` {cell(pkg['version'])}: `{name}`\n\n"
                               f"{f}text\n{text.rstrip()}\n{f}\n")
                continue
            inner = name[len("META-INF/"):] if name.startswith("META-INF/") else name
            rel = f"{FILES_DIR}/" + safe_path(f"{pkg['ident'].replace(':', '/')}@{pkg['version']}", inner)
            add_file(rel, data)
            bundled.append(f"| `{pkg['ident']}` | `{name}` | [{rel}]({rel}) |")
    for row in settings.get("built-in") or []:
        ok = allowed | set(row.get("allow", []))
        chosen = choose(parse_expression(row["license"]), ok)
        if chosen is None:
            raise NoticeError(f"{part}: the built-in row {row['name']!r} is under {row['license']}, which isn't "
                              "allowed")
        used.update(i for c in chosen for i in text_ids(c))
    texts = []
    for spdx in sorted(used):
        src = os.path.join(texts_dir, f"{spdx}.txt")
        if not os.path.isfile(src):
            raise NoticeError(f"no text for {spdx}: add {TEXTS}/{spdx}.txt (https://spdx.org/licenses/{spdx}.html)")
        rel = f"{FILES_DIR}/{safe_path(spdx)}.txt"
        with open(src, "rb") as f:
            add_file(rel, f.read())
        texts.append(f"| {spdx} | [{rel}]({rel}) |")
    built_in = [f"| {cell(r['name'])} | {cell(r['version'])} | {cell(r['license'])} | {cell(r['copyright'])} |"
                for r in settings.get("built-in") or []]
    md = [
        "# Third-party notices",
        "",
        f"The third-party works in what `{part}/` ships, with their licenses and copyright notices. Written by",
        f"`{SCRIPT}` from the part's build: runtime dependencies only, test and build tools left out. CI fails",
        "when this file or `third-party-licenses/` differs from the build, or a license isn't allowed by",
        f"`config/license-allowlist.json` or `{part}/{CONFIG}`. To refresh both:",
        f"`python3 -I {SCRIPT} update {part}`.",
        "",
        "| Package | Version | License | Copyright |",
        "| --- | --- | --- | --- |",
        *rows,
        *built_in,
        "",
        "A copyright marked \"named in\" comes from the package's metadata, as its files have no copyright line.",
        "",
        "## License texts",
        "",
        "| License | Text |",
        "| --- | --- |",
        *texts,
        "",
        "## Other license files in the packages",
        "",
        "License files the packages carry, for their own code and for works bundled inside them, copied unchanged.",
        "",
        "| Package | File | Copy |",
        "| --- | --- | --- |",
        *(bundled or ["| — | — | — |"]),
        "",
        "## NOTICE files",
        "",
        "Each package's NOTICE file, unchanged." if notices else "No package has a NOTICE file.",
        "",
        *notices,
    ]
    return "\n".join(md).rstrip("\n") + "\n", files


RELEASE = os.path.join(".github", "workflows", "cli-release.yml")
RELEASE_TARGET = re.compile(r"^\s*-?\s*target:\s*([A-Za-z0-9_-]+)\s*$", re.MULTILINE)
ARCHES = {"x86_64": "amd64", "amd64": "amd64", "aarch64": "arm64", "arm64": "arm64"}


def release_name(target, ecosystem):
    """A go (GOOS/GOARCH) or cargo (triple) target as the release names it: linux-amd64, macos-arm64."""
    if ecosystem == "go":
        goos, _, goarch = target.partition("/")
        return f"{'macos' if goos == 'darwin' else goos}-{goarch}"
    arch = ARCHES.get(target.split("-")[0], target.split("-")[0])
    os_name = "linux" if "-linux-" in target else "macos" if "-apple-darwin" in target else target
    return f"{os_name}-{arch}"


def check_release_targets(root, part, settings):
    """The CLI's release builds only targets the notices were read for (go and cargo list per target)."""
    path = os.path.join(root, RELEASE)
    if part != "cli" or settings["ecosystem"] not in ("go", "cargo") or not os.path.isfile(path):
        return
    default = ["linux/amd64"] if settings["ecosystem"] == "go" else []
    read_for = {release_name(t, settings["ecosystem"]) for t in settings.get("targets") or default}
    released = [t.replace("darwin", "macos") for t in RELEASE_TARGET.findall(read(path))]
    missing = [t for t in released if t not in read_for]
    if missing:
        raise NoticeError(f"{RELEASE} builds {', '.join(missing)}, but cli/{CONFIG}'s targets don't have "
                          f"{'it' if len(missing) == 1 else 'them'}; add the target there and run update")


def generate(root, part):
    settings = load_settings(root, part)
    check_release_targets(root, part, settings)
    allowed, names = load_allowlist(root)
    part_dir = os.path.join(root, part)
    texts_dir = os.path.join(root, TEXTS)
    eco = settings["ecosystem"]
    if eco == "maven":
        pkgs = read_maven(part_dir, settings, names)
    elif eco == "go":
        pkgs = read_go(part_dir, settings, texts_dir)
    elif eco == "cargo":
        pkgs = read_cargo(part_dir, settings)
    else:
        pkgs = read_npm(part_dir, settings)
    md, files = build(part, pkgs, settings, allowed, texts_dir)
    return md, files, len(pkgs)


def existing_files(part_dir):
    found = {}
    base = os.path.join(part_dir, FILES_DIR)
    for dirpath, _dirs, filenames in os.walk(base):
        for name in filenames:
            full = os.path.join(dirpath, name)
            with open(full, "rb") as f:
                found[os.path.relpath(full, part_dir).replace(os.sep, "/")] = f.read()
    return found


def check_part(root, part, md, files, count):
    part_dir = os.path.join(root, part)
    path = os.path.join(part_dir, NOTICES)
    have = existing_files(part_dir)
    problems = []
    if not os.path.isfile(path) or read(path) != md:
        problems.append(f"{part}/{NOTICES}")
    problems += [f"{part}/{p} (missing or changed)" for p in sorted(files) if have.get(p) != files[p]]
    problems += [f"{part}/{p} (no longer shipped)" for p in sorted(set(have) - set(files))]
    if problems:
        print(f"third-party-notices: {part} is out of date: " + ", ".join(problems), file=sys.stderr)
        print(f"Run `python3 -I {SCRIPT} update {part}` and commit the result.", file=sys.stderr)
        return False
    print(f"third-party-notices: {part} is up to date ({count} package{'' if count == 1 else 's'})")
    return True


def update_part(root, part, md, files):
    part_dir = os.path.join(root, part)
    base = os.path.join(part_dir, FILES_DIR)
    if os.path.isdir(base):
        shutil.rmtree(base)
    for rel, data in files.items():
        full = os.path.join(part_dir, *rel.split("/"))
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "wb") as f:
            f.write(data)
    with open(os.path.join(part_dir, NOTICES), "w", encoding="utf-8", newline="\n") as f:
        f.write(md)
    plural = "" if len(files) == 1 else "s"
    print(f"third-party-notices: wrote {part}/{NOTICES} and {len(files)} file{plural} in {part}/{FILES_DIR}/")


def main(argv, root=ROOT, gen=generate):
    if len(argv) < 2 or argv[1] not in ("update", "check") or any(p not in PARTS for p in argv[2:]):
        print(__doc__, file=sys.stderr)
        return 2
    parts = argv[2:] or [p for p in PARTS if os.path.isfile(os.path.join(root, p, CONFIG))]
    if not parts:
        print(f"third-party-notices: no part has a {CONFIG}", file=sys.stderr)
        return 1
    ok = True
    for part in parts:
        if not os.path.isfile(os.path.join(root, part, CONFIG)):
            print(f"third-party-notices: {part}/{CONFIG} is missing", file=sys.stderr)
            ok = False
            continue
        try:
            md, files, count = gen(root, part)
        except NoticeError as e:
            print(f"third-party-notices: {e}", file=sys.stderr)
            ok = False
            continue
        if argv[1] == "check":
            ok = check_part(root, part, md, files, count) and ok
        else:
            update_part(root, part, md, files)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
