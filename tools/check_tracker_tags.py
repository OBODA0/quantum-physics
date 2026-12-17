#!/usr/bin/env python3
"""Every issue and pull request names its effort.

The rule, from AGENTS.md: exactly one `effort:<slug>` label, set when the item is created, matching
the effort's wayfinder map. The authoritative list is the repository's own labels
(`gh label list --search 'effort:'`); this check requires exactly one `effort:<slug>` label on each
item rather than a list copied here. Nothing infers it later, because an inferred label is a guess and an untagged item
disappears from the project views, which is how work gets lost.

    python3 tools/check_tracker_tags.py      # exits 1 and lists every offender

Needs the gh CLI, authenticated, run from the repository root.
"""
import json
import re
import subprocess
import sys

EFFORT_LABEL = re.compile(r"^effort:[a-z0-9][a-z0-9-]*$")


def gh_json(args):
    p = subprocess.run(["gh", *args], capture_output=True, text=True)
    if p.returncode != 0:
        sys.exit("gh failed: " + (p.stderr or "").strip())
    return json.loads(p.stdout)


def rows():
    issues = gh_json(["issue", "list", "--state", "all", "--limit", "1000",
                      "--json", "number,title,labels,state"])
    prs = gh_json(["pr", "list", "--state", "all", "--limit", "1000",
                   "--json", "number,title,labels,state"])
    return issues, prs


def main():
    issues, prs = rows()
    bad = []
    for kind, batch in (("issue", issues), ("pull request", prs)):
        for item in batch:
            names = [label["name"] for label in item["labels"]]
            efforts = [name for name in names if name.startswith("effort:")]
            if len(efforts) != 1 or not EFFORT_LABEL.match(efforts[0]):
                bad.append((kind, item["number"], item["state"], item["title"]))
    if not bad:
        print(f"tracker labels   ok    {len(issues)} issues and {len(prs)} pull requests, "
              f"exactly one effort:<slug> each")
        return 0
    for kind, number, state, title in bad:
        print(f"{kind} {number} ({state}): not exactly one effort:<slug> label - {title[:70]}")
    print(f"{len(bad)} tracker item(s) without exactly one effort:<slug> label; "
          f"every issue and PR names its effort exactly once")
    return 1


if __name__ == "__main__":
    sys.exit(main())
