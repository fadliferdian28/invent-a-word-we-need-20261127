#!/usr/bin/env python3
"""Copy the invented-word entry to /output/entry.txt, verified byte for byte."""

import hashlib
import os
import sys

EXPECTED_SHA256 = "95e9daee7493858a00577d6a7926a79f614603020e8673111c8da6c440ae1403"

MAX_CHARS = 140


def fail(message):
    print("error: " + message, file=sys.stderr)
    return 1


def main(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.txt")

    if len(argv) > 1:
        destination = os.path.abspath(argv[1])
    elif os.environ.get("MAKEFUN_OUTPUT_DIR"):
        destination = os.path.join(os.path.abspath(os.environ["MAKEFUN_OUTPUT_DIR"]), "entry.txt")
    else:
        destination = "/output/entry.txt"

    try:
        with open(source, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        return fail("cannot read source entry.txt: %s" % exc)

    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        return fail("entry.txt is not valid UTF-8: %s" % exc)

    if not text.strip():
        return fail("entry.txt is only white space")

    if not 1 <= len(text) <= MAX_CHARS:
        return fail("entry.txt is %d characters, outside the 1-%d gate" % (len(text), MAX_CHARS))

    digest = hashlib.sha256(raw).hexdigest()
    if digest != EXPECTED_SHA256:
        return fail("entry.txt sha256 %s does not match EXPECTED_SHA256 %s" % (digest, EXPECTED_SHA256))

    if os.path.exists(destination) and os.path.samefile(source, destination):
        return fail("source and destination are the same file: %s" % destination)

    try:
        os.makedirs(os.path.dirname(destination) or ".", exist_ok=True)
        with open(destination, "wb") as handle:
            handle.write(raw)
    except OSError as exc:
        return fail("cannot write %s: %s" % (destination, exc))

    print("wrote %d bytes to %s (sha256 %s)" % (len(raw), destination, digest))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
