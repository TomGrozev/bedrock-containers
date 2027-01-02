#!/usr/bin/env python3
"""Print the upstream image an app builds on, as `<repository>:<tag>`.

Usage: upstream-ref.py apps/<app>/docker-bake.hcl

Reads the `# renovate: datasource=docker depName=<repository>` annotation that
sits directly above `variable "VERSION"` and pairs it with that variable's
default tag. Prints nothing when the app has no such annotation, because it has
no upstream image to compare with.

Exit 0: done. Exit 2: the bake file could not be read.
"""

import argparse
import re
import sys

ANNOTATION = re.compile(r"^\s*#\s*renovate:\s*datasource=docker\s+depName=(\S+)\s*$")
VERSION_BLOCK = re.compile(r'^\s*variable\s+"VERSION"\s*\{')
DEFAULT = re.compile(r'^\s*default\s*=\s*"([^"]+)"')


def upstream_ref(text):
    """Return `<repository>:<tag>`, or None when the file declares no upstream."""
    lines = text.splitlines()
    for index, line in enumerate(lines):
        annotation = ANNOTATION.match(line)
        if not annotation or index + 1 == len(lines):
            continue
        if not VERSION_BLOCK.match(lines[index + 1]):
            continue
        for line in lines[index + 2 :]:
            if line.strip() == "}":
                break
            default = DEFAULT.match(line)
            if default:
                return f"{annotation.group(1)}:{default.group(1)}"
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("bake")
    args = parser.parse_args()
    try:
        with open(args.bake, encoding="utf-8") as handle:
            text = handle.read()
    except OSError as error:
        # The workflow captures stdout as the image name.
        print(f"::error::Cannot read {args.bake}: {error!r}", file=sys.stderr)
        return 2
    ref = upstream_ref(text)
    if ref:
        print(ref)
    return 0


if __name__ == "__main__":
    sys.exit(main())
