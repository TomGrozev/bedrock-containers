#!/usr/bin/env python3
"""Decide whether a new image may be published, from Grype JSON reports.

Usage: grype-gate.py NEW.json [PUBLISHED.json | --upstream UPSTREAM.json] [--verdict-file FILE]

Only high and critical findings count. Publish when the new image has none, or
when neither its total nor its criticals are higher than the published image's.
For a first publish, --upstream compares with the upstream image the app builds
on instead. The new image must then have fewer in total and no more criticals.
Leave both out when there is nothing to compare with; findings then block.

Exit 0: publish. Exit 1: block. Exit 2: a report could not be read.
"""

import argparse
import json
import os
import sys

SEVERITIES = ("Critical", "High")


def findings(path):
    """Map each distinct (id, package, version) to its worst counted severity."""
    with open(path, encoding="utf-8") as handle:
        matches = json.load(handle)["matches"]
    # Anything but a list must not read as "no findings".
    if not isinstance(matches, list):
        raise ValueError('"matches" is not a list')
    found = {}
    for match in matches:
        severity = match["vulnerability"]["severity"]
        if severity not in SEVERITIES:
            continue
        key = (
            match["vulnerability"]["id"],
            match["artifact"]["name"],
            match["artifact"]["version"],
        )
        if found.get(key) != "Critical":
            found[key] = severity
    return found


def criticals(found):
    return sum(severity == "Critical" for severity in found.values())


def counts(found):
    return f"{criticals(found)} critical, {len(found) - criticals(found)} high"


def decide(new, published, upstream):
    if not new:
        return True, "the new image has no high or critical findings."
    if published is not None:
        if len(new) <= len(published) and criticals(new) <= criticals(published):
            return True, "no more high+critical findings than the published image, and no more criticals."
        return False, "the new image is worse than the published image."
    if upstream is not None:
        if len(new) < len(upstream) and criticals(new) <= criticals(upstream):
            return True, "fewer high+critical findings than the upstream image, and no more criticals."
        return False, "the new image is not better than the upstream image."
    return False, "the new image has findings and there is no published or upstream image to compare with."


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("new")
    parser.add_argument("published", nargs="?")
    parser.add_argument("--upstream")
    parser.add_argument("--verdict-file")
    args = parser.parse_args()
    if args.published is not None and args.upstream is not None:
        parser.error("give PUBLISHED.json or --upstream, not both")

    reports = []
    for path in (args.new, args.published, args.upstream):
        try:
            reports.append(None if path is None else findings(path))
        except (OSError, ValueError, KeyError, TypeError) as error:
            print(f"::error::Cannot read Grype report {path}: {error!r}")
            return 2
    new, published, upstream = reports

    publish, reason = decide(new, published, upstream)
    lines = [f"{'PUBLISH' if publish else 'BLOCK'}: {reason}", f"- new image: {counts(new)}"]
    for name, other in (("published", published), ("upstream", upstream)):
        if other is not None:
            lines.append(f"- {name} image: {counts(other)}")
    verdict = "\n".join(lines) + "\n"

    print(verdict, end="")
    if publish and new:
        print(f"::warning::Publishing with high or critical findings left: {counts(new)}.")
    if args.verdict_file:
        with open(args.verdict_file, "w", encoding="utf-8") as handle:
            handle.write(verdict)

    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as handle:
            handle.write(verdict)
            if new:
                handle.write("\nFindings in the new image:\n\n")
                for (vuln, name, version), severity in sorted(
                    new.items(), key=lambda item: (item[1] != "Critical", item[0])
                ):
                    handle.write(f"- {severity}: {vuln} in `{name}` {version}\n")

    return 0 if publish else 1


if __name__ == "__main__":
    sys.exit(main())
