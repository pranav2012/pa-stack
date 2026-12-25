#!/usr/bin/env python3
"""Report upstream skill changes since the versions pastack was built from.

  upstream_check.py                      report changes for every source
  upstream_check.py --diff               also print the patch of each tracked file
  upstream_check.py --mark <source> <sha>  record <sha> as the version now ported
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

MANIFEST = Path.home() / "pa-stack" / "upstream.json"


def gh_json(path: str):
    out = subprocess.run(["gh", "api", path], capture_output=True, text=True)
    if out.returncode != 0:
        sys.exit(f"gh api {path} failed: {out.stderr.strip()}")
    return json.loads(out.stdout)


def git(repo_dir: str, *args: str) -> str:
    out = subprocess.run(["git", "-C", repo_dir, *args], capture_output=True, text=True)
    if out.returncode != 0:
        sys.exit(f"git {args[0]} failed: {out.stderr.strip()}")
    return out.stdout


def compare_files(repo: str, base: str, head: str, root: str, with_patch: bool) -> list[dict]:
    """Changed files under root, from git itself: GitHub's compare API silently stops at 300 files."""
    status_names = {"A": "added", "D": "removed", "M": "modified", "T": "modified"}
    span = ["--no-renames", base, head, "--"]
    with tempfile.TemporaryDirectory() as tmp:
        git(tmp, "init", "-q")
        git(tmp, "remote", "add", "origin", f"https://github.com/{repo}")
        git(tmp, "fetch", "-q", "--depth=1", "--filter=blob:none", "origin", base, head)
        statuses = dict(line.split("\t")[::-1] for line in git(tmp, "diff", "--name-status", *span, root).splitlines())
        files = []
        for line in git(tmp, "diff", "--numstat", *span, root).splitlines():
            added, removed, path = line.split("\t")
            files.append({
                "filename": path,
                "status": status_names[statuses[path]],
                "additions": added,
                "deletions": removed,
                "patch": git(tmp, "diff", *span, path) if with_patch else None,
            })
        return files


def skill_dir(path: str, root: str) -> str | None:
    """Skill folder (relative to root) that a file belongs to, e.g. 'engineering/tdd'."""
    if not path.startswith(root + "/"):
        return None
    parts = path[len(root) + 1:].split("/")
    return "/".join(parts[:-1]) if len(parts) > 1 else None


def owners(dir_: str, tracked: dict[str, list[str]]) -> list[str]:
    return [skill for upstream, skills in tracked.items()
            if dir_ == upstream or dir_.startswith(upstream + "/") for skill in skills]


def report(manifest: dict, show_diff: bool) -> None:
    for name, src in manifest["sources"].items():
        tracked: dict[str, list[str]] = {}
        for skill, refs in manifest["skills"].items():
            for ref_src, ref_dir in refs:
                if ref_src == name:
                    tracked.setdefault(ref_dir, []).append(skill)

        head = gh_json(f"repos/{src['repo']}/commits/{src['branch']}")["sha"]
        print(f"\n## {name} ({src['repo']})")
        if head == src["sha"]:
            print("up to date")
            continue
        print(f"recorded {src['sha'][:10]} -> latest {head[:10]}")
        print(f"compare: https://github.com/{src['repo']}/compare/{src['sha']}...{head}")

        hits, untracked = {}, {}
        for f in compare_files(src["repo"], src["sha"], head, src["root"], show_diff):
            dir_ = skill_dir(f["filename"], src["root"])
            if not dir_:
                continue
            matched = sorted(set(owners(dir_, tracked)))
            line = f"  {f['status']:<9} {f['filename']} (+{f['additions']}/-{f['deletions']})"
            if matched:
                for s in matched:
                    hits.setdefault(s, []).append((line, f["patch"]))
            else:
                new = f["status"] == "added" and f["filename"].endswith("/SKILL.md")
                untracked.setdefault(dir_, []).append(line + ("  <- new skill" if new else ""))

        if not hits and not untracked:
            print("no skill files changed")
        for skill, lines in sorted(hits.items()):
            print(f"\n### affects {skill}")
            for line, patch in lines:
                print(line)
                if show_diff and patch:
                    print("\n".join("      " + l for l in patch.splitlines()))
        if untracked:
            print("\n### upstream skills pastack doesn't track")
            for d, lines in sorted(untracked.items()):
                print(f"  {d}/")
                print("\n".join("  " + l for l in lines))
        print(f"\nlatest sha for --mark: {head}")


def mark(manifest: dict, source: str, sha: str) -> None:
    if source not in manifest["sources"]:
        sys.exit(f"unknown source {source}; expected one of {', '.join(manifest['sources'])}")
    MANIFEST.write_text(MANIFEST.read_text().replace(manifest["sources"][source]["sha"], sha))
    print(f"recorded {source} at {sha}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--diff", action="store_true")
    p.add_argument("--mark", nargs=2, metavar=("SOURCE", "SHA"))
    args = p.parse_args()
    manifest = json.loads(MANIFEST.read_text())
    if args.mark:
        mark(manifest, *args.mark)
    else:
        report(manifest, args.diff)


if __name__ == "__main__":
    main()
