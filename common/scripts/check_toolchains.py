#!/usr/bin/env python3
"""Fails when a pinned toolchain is older than the newest stable release, and says what to bump.

Dependabot doesn't move these pins, so this check, run nightly (`.github/workflows/toolchains.yml`, never on pull
requests), is the signal that one is behind. It reads each toolchain's official release feed over https:

| File | Pin | Compared with (feed) |
| --- | --- | --- |
| rust-toolchain.toml | `channel = "X.Y.Z"` | The stable channel's Rust (static.rust-lang.org channel manifest) |
| .nvmrc | `X.Y.Z` | The newest LTS release (nodejs.org/dist/index.json) |
| go.mod | `go X.Y.Z` | The newest stable release (go.dev/dl/?mode=json) |
| .mvn/wrapper/maven-wrapper.properties | `distributionUrl` | The newest X.Y.Z of the pin's major line (Maven Central) |

Maven is compared within its major line (3.x with the newest 3.x), so moving to a new major stays a deliberate
choice; a newer major is mentioned, never a failure. Only files that exist are checked; a pin that isn't a version
(`stable`, `lts/*`) is reported and skipped. A feed that can't be read or parsed makes that toolchain "unknown":
reported, never a failure. Exit 1 only when a pin is behind.
Folders that hold downloaded or built files are skipped, as in check_lockfiles.py.

Usage: python3 -I scripts/check_toolchains.py [--feed NAME=URL]... [ROOT]
NAME is rust, node, go or maven; --feed points a feed elsewhere (the tests use file:// stand-ins).
"""
import argparse
import http.client
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

SKIP = {".git", "node_modules", "target", "dist", "build", "vendor", ".venv", "__pycache__", ".gradle"}
FEEDS = {
    "rust": "https://static.rust-lang.org/dist/channel-rust-stable.toml",
    "node": "https://nodejs.org/dist/index.json",
    "go": "https://go.dev/dl/?mode=json",
    "maven": "https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/maven-metadata.xml",
}
TIMEOUT = 30
VERSION = re.compile(r"\d+(?:\.\d+){1,2}")


class Unknown(Exception):
    pass


def parse(text):
    """A plain version (1.2 or 1.2.3) as a tuple, or None."""
    text = text.strip().removeprefix("v")
    return tuple(int(p) for p in text.split(".")) if VERSION.fullmatch(text) else None


def show(version):
    return ".".join(str(p) for p in version)


def fetch(url):
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT) as r:
            return r.read().decode("utf-8")
    except (OSError, ValueError, http.client.HTTPException) as e:
        raise Unknown(f"can't read {url}: {e}") from e


def newest_rust(text):
    m = re.search(r'^\[pkg\.rust\]\s*\nversion = "(\d+\.\d+\.\d+)[ "]', text, re.MULTILINE)
    if not m:
        raise Unknown("no [pkg.rust] version in the channel manifest")
    return parse(m.group(1))


def newest_node(text):
    try:
        versions = [parse(e["version"]) for e in json.loads(text) if e.get("lts")]
    except (ValueError, TypeError, KeyError, AttributeError) as e:
        raise Unknown(f"unexpected Node index: {e}") from e
    versions = [v for v in versions if v]
    if not versions:
        raise Unknown("no LTS release in the Node index")
    return max(versions)


def newest_go(text):
    try:
        versions = [parse(e["version"].removeprefix("go")) for e in json.loads(text) if e.get("stable")]
    except (ValueError, TypeError, KeyError, AttributeError) as e:
        raise Unknown(f"unexpected Go release list: {e}") from e
    versions = [v for v in versions if v]
    if not versions:
        raise Unknown("no stable release in the Go release list")
    return max(versions)


def maven_releases(text):
    """Every unqualified X.Y.Z release in the Maven metadata."""
    try:
        versions = [parse(v.text or "") for v in ET.fromstring(text).iter("version")]
    except ET.ParseError as e:
        raise Unknown(f"unexpected Maven metadata: {e}") from e
    versions = [v for v in versions if v and len(v) == 3]
    if not versions:
        raise Unknown("no release in the Maven metadata")
    return versions


def newest_maven(text):
    return max(maven_releases(text))


def pin_rust(text):
    m = re.search(r'^\s*channel\s*=\s*"([^"]*)"', text, re.MULTILINE)
    return m.group(1) if m else ""


def pin_node(text):
    return text.strip()


def pin_go(text):
    m = re.search(r"^go\s+(\S+)\s*$", text, re.MULTILINE)
    return m.group(1) if m else ""


def pin_maven(text):
    m = re.search(r"^distributionUrl=.*/apache-maven-([^/]+?)-bin\.(?:zip|tar\.gz)\s*$", text, re.MULTILINE)
    return m.group(1) if m else ""


# name, file name (or path suffix), how to read the pin, how to read the feed, what to bump
TOOLCHAINS = (
    ("rust", "rust-toolchain.toml", pin_rust, newest_rust,
     'set channel = "{new}" (and rust-version in Cargo.toml, if it has one)'),
    ("node", ".nvmrc", pin_node, newest_node,
     "write {new} to .nvmrc (and engines.node in package.json, if it has one)"),
    ("go", "go.mod", pin_go, newest_go, "run go mod edit -go={new}, then go mod tidy"),
    ("maven", os.path.join(".mvn", "wrapper", "maven-wrapper.properties"), pin_maven, newest_maven,
     "set distributionUrl to apache-maven-{new}-bin.zip and distributionSha256Sum to that file's SHA-256"),
)


def pinned_files(root):
    """(toolchain, relative path) for every pin file under root, in a stable order."""
    found = []
    for folder, dirs, _ in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP)
        for tool in TOOLCHAINS:
            path = os.path.join(folder, tool[1])
            if os.path.isfile(path):
                found.append((tool, os.path.relpath(path, root)))
    return found


def compare(pin, newest):
    """Whether pin is behind newest; a go line like 1.27 is compared on its minor version only."""
    return pin < newest[:len(pin)]


def check(root, feeds):
    """Report lines and whether any pin is behind."""
    lines, behind, cache = [], False, {}
    for (name, _, read_pin, read_feed, bump), rel in pinned_files(root):
        with open(os.path.join(root, rel), encoding="utf-8") as f:
            raw = read_pin(f.read())
        pin = parse(raw)
        if pin is None:
            lines.append(f"{rel}: {name} pin {raw!r} is no version; skipped")
            continue
        if name not in cache:
            try:
                text = fetch(feeds[name])
                cache[name] = maven_releases(text) if name == "maven" else read_feed(text)
            except Unknown as e:
                cache[name] = e
        newest, note = cache[name], ""
        if name == "maven" and not isinstance(newest, Unknown):
            line = [v for v in newest if v[0] == pin[0]]
            later = [v for v in newest if v[0] > pin[0]]
            if later:
                note = f"; {show(max(later))} is a new major line, a deliberate upgrade"
            newest = max(line) if line else Unknown(f"no {pin[0]}.x release in the Maven metadata")
        if isinstance(newest, Unknown):
            lines.append(f"{rel}: {name} {show(pin)}, newest unknown ({newest})")
        elif compare(pin, newest):
            behind = True
            lines.append(f"{rel}: {name} {show(pin)} is behind {show(newest)}: {bump.format(new=show(newest))}{note}")
        else:
            lines.append(f"{rel}: {name} {show(pin)} is current (newest {show(newest)}{note})")
    return lines, behind


def main(argv):
    p = argparse.ArgumentParser(description="Flags toolchain pins older than the newest stable release.")
    p.add_argument("--feed", action="append", default=[], metavar="NAME=URL")
    p.add_argument("root", nargs="?", default=".")
    args = p.parse_args(argv[1:])
    feeds = dict(FEEDS)
    for item in args.feed:
        name, _, url = item.partition("=")
        if name not in FEEDS or not url:
            p.error(f"--feed {item!r}: want NAME=URL with NAME one of {', '.join(FEEDS)}")
        feeds[name] = url
    lines, behind = check(args.root, feeds)
    for line in lines:
        print(line)
    if not lines:
        print("check_toolchains: no toolchain pins found")
    elif behind:
        print("check_toolchains: a toolchain is behind; bump it in its own pull request", file=sys.stderr)
        return 1
    else:
        print("check_toolchains: no toolchain is behind")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
