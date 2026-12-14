#!/usr/bin/env python3
"""Turns on branch protection for {{DEFAULT_BRANCH}} on GitHub, through `gh api`.

A developer runs this, never an agent: it changes the repository's settings with the developer's own GitHub rights,
and the rules it sets are the ones an agent works under. The agent hook (`guard.py agent-hook`) refuses it, but for
`--dry-run` and `--verify`, which change nothing.

What it sets on the branch:

| Rule | Value |
| --- | --- |
| Pull request before merging | Required; `--approvals N` reviews (default 0, so one developer and an agent can work) |
| Status checks | Every name in `.github/required-checks` must pass; the branch need not be up to date first |
| Admins | Held to the same rules (`enforce_admins`) |
| Force pushes, deletion | Not allowed |

Branch protection needs a public repository, or a private one on a paid GitHub plan.

Usage:
  python3 -I scripts/protect_branch.py [--repo OWNER/REPO] [--branch BRANCH] [--approvals N] [--dry-run | --verify]

In the templates repository itself, run as `common/scripts/protect_branch.py`, it protects `master` with the
repository's own `.github/required-checks`.

Without `--repo`, `gh` fills `{owner}/{repo}` from the current folder's GitHub remote. `--dry-run` prints the
`gh api` calls and the request body and calls nothing. `--verify` only reads the branch's protection and exits 1
when a rule above is missing (a required check, pull requests, admins, force pushes, deletion): the check behind
the roadmap's Phase 0 item, which an agent may run.
"""
import argparse
import json
import os
import re
import shlex
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECKS_FILE = os.path.join(".github", "required-checks")
DEFAULT_BRANCH = "{{DEFAULT_BRANCH}}"
# Unfilled, as common/scripts/protect_branch.py in the templates repository itself: it protects that repository's
# master with the root's .github/required-checks, not common/'s template of it (D-032).
if DEFAULT_BRANCH.startswith("{" * 2) and os.path.basename(ROOT) == "common":
    ROOT, DEFAULT_BRANCH = os.path.dirname(ROOT), "master"


def required_checks(root):
    path = os.path.join(root, CHECKS_FILE)
    with open(path, encoding="utf-8") as f:
        names = [s.strip() for s in f if s.strip() and not s.lstrip().startswith("#")]
    return list(dict.fromkeys(names))


def body(checks, approvals):
    return {
        "required_status_checks": {"strict": False, "checks": [{"context": c} for c in checks]},
        "enforce_admins": True,
        "required_pull_request_reviews": {
            "required_approving_review_count": approvals,
            "dismiss_stale_reviews": False,
            "require_code_owner_reviews": False,
        },
        "restrictions": None,
        "required_linear_history": False,
        "allow_force_pushes": False,
        "allow_deletions": False,
    }


def differences(protection, checks):
    """What the branch's protection (GitHub's JSON) lacks of the rules this script sets."""
    found = []
    status = protection.get("required_status_checks") or {}
    have = {c.get("context") for c in status.get("checks") or []} | set(status.get("contexts") or [])
    found += [f"check {c!r} is not required" for c in checks if c not in have]
    if not protection.get("required_pull_request_reviews"):
        found.append("pull requests are not required")
    if not (protection.get("enforce_admins") or {}).get("enabled"):
        found.append("admins are not held to the rules")
    if (protection.get("allow_force_pushes") or {}).get("enabled", True):
        found.append("force pushes are allowed")
    if (protection.get("allow_deletions") or {}).get("enabled", True):
        found.append("the branch can be deleted")
    return found


def verify(path, branch, checks):
    shown = subprocess.run(["gh", "api", path], text=True, capture_output=True, check=False)
    if shown.returncode:
        sys.stderr.write(shown.stdout + shown.stderr)
        print(f"protect_branch: {branch} is not protected, or gh can't read it", file=sys.stderr)
        return 1
    try:
        found = differences(json.loads(shown.stdout), checks)
    except (ValueError, AttributeError) as e:
        print(f"protect_branch: unexpected answer from GitHub: {e}", file=sys.stderr)
        return 1
    for line in found:
        print(f"protect_branch: {branch}: {line}")
    if found:
        print("protect_branch: ask a developer to run scripts/protect_branch.py", file=sys.stderr)
        return 1
    print(f"protect_branch: {branch} is protected; checks: {', '.join(checks)}")
    return 0


def main(argv):
    p = argparse.ArgumentParser(prog="protect_branch.py", description=__doc__.split("\n")[0])
    p.add_argument("--repo", help="OWNER/REPO; default: the current folder's GitHub repository")
    p.add_argument("--branch", default=DEFAULT_BRANCH)
    p.add_argument("--approvals", type=int, default=0, choices=range(0, 7), metavar="N")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="print the gh api calls, call nothing")
    mode.add_argument("--verify", action="store_true", help="read the protection and say what is missing")
    args = p.parse_args(argv[1:])

    repo = args.repo or "{owner}/{repo}"
    if args.repo and not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", args.repo):
        print(f"protect_branch: --repo {args.repo!r} is not OWNER/REPO", file=sys.stderr)
        return 2
    if not re.fullmatch(r"[A-Za-z0-9._/-]+", args.branch) or ".." in args.branch:
        print(f"protect_branch: --branch {args.branch!r} is not a plain branch name", file=sys.stderr)
        return 2
    try:
        checks = required_checks(ROOT)
    except OSError as e:
        print(f"protect_branch: can't read {CHECKS_FILE}: {e.strerror}", file=sys.stderr)
        return 2
    if not checks:
        print(f"protect_branch: {CHECKS_FILE} names no checks", file=sys.stderr)
        return 2

    path = f"repos/{repo}/branches/{args.branch}/protection"
    payload = json.dumps(body(checks, args.approvals), indent=2)
    put = ["gh", "api", "--method", "PUT", "-H", "Accept: application/vnd.github+json", path, "--input", "-"]
    get = ["gh", "api", path, "--jq", "{checks: [.required_status_checks.checks[].context],"
           " approvals: .required_pull_request_reviews.required_approving_review_count,"
           " enforce_admins: .enforce_admins.enabled, force_pushes: .allow_force_pushes.enabled,"
           " deletions: .allow_deletions.enabled}"]

    if args.verify:
        return verify(path, args.branch, checks)
    if args.dry_run:
        print(shlex.join(put) + " <<'JSON'")
        print(payload)
        print("JSON")
        print(shlex.join(get))
        return 0

    print(f"protect_branch: protecting {args.branch} of {args.repo or 'this repository'}; checks: {', '.join(checks)}")
    done = subprocess.run(put, input=payload, text=True, capture_output=True, check=False)
    if done.returncode:
        sys.stderr.write(done.stdout + done.stderr)
        print("protect_branch: GitHub refused the change; nothing else was done", file=sys.stderr)
        return 1
    shown = subprocess.run(get, text=True, capture_output=True, check=False)
    sys.stdout.write(shown.stdout)
    if shown.returncode:
        sys.stderr.write(shown.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
