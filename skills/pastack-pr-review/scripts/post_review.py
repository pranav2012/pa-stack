#!/usr/bin/env python3
"""
Posts a GitHub PR review (verdict + inline comments) via `gh api`.
Used by the pastack-pr-review skill after the user has approved findings.
Requires: gh (authenticated).
"""
import argparse
import json
import subprocess
import sys


def gh(*args: str, stdin: str | None = None) -> dict:
    """Runs gh and returns its JSON. On failure prints stdout too: that's where gh api puts GitHub's reason."""
    result = subprocess.run(["gh", *args], input=stdin, text=True, capture_output=True)
    if result.returncode != 0:
        print(result.stdout, result.stderr, sep="\n", file=sys.stderr)
        sys.exit(1)
    return json.loads(result.stdout)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", required=True, help="owner/name")
    p.add_argument("--pr", required=True, help="PR number")
    p.add_argument("--event", required=True, choices=["COMMENT", "APPROVE", "REQUEST_CHANGES"])
    p.add_argument("--body", default="", help="Overall review body; omit for inline-comments-only reviews")
    p.add_argument("--comments-file", help="JSON file: array of {path, line, body, [side], [start_line]}")
    p.add_argument("--commit", required=True, help="Full head SHA that was reviewed; exits 2 if the PR has moved past it")
    p.add_argument("--dry-run", action="store_true", help="Print the payload instead of posting")
    args = p.parse_args()

    comments = []
    if args.comments_file:
        with open(args.comments_file) as f:
            comments = json.load(f)
        for c in comments:
            c.setdefault("side", "RIGHT")

    head = gh("pr", "view", args.pr, "--repo", args.repo, "--json", "headRefOid")["headRefOid"]
    if head != args.commit:
        print(f"Head moved: reviewed {args.commit}, PR is now at {head}. Nothing posted.", file=sys.stderr)
        sys.exit(2)

    payload = {
        "commit_id": args.commit,
        "body": args.body,
        "event": args.event,
        "comments": comments,
    }

    if args.dry_run:
        print(json.dumps(payload, indent=2))
        return

    review = gh("api", f"repos/{args.repo}/pulls/{args.pr}/reviews",
                "--method", "POST", "--input", "-", stdin=json.dumps(payload))
    print(f"Posted review {review.get('id')}: {review.get('html_url')}")


if __name__ == "__main__":
    main()
