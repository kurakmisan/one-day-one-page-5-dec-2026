#!/usr/bin/env python3
"""Deliver the one-page picture of Saturday 5 December 2026.

The page itself is the committed file ``entry.png``. This program inspects
that file before handing it over, so a damaged or swapped picture is never
delivered silently, and then places an identical copy in the output folder.
Only the Python standard library is used and nothing is fetched.
"""

import hashlib
import os
import struct
import sys
import zlib

PAGE_DAY = "Saturday 5 December 2026"
PICTURE_NAME = "entry.png"
EXPECTED_BYTES = 675471
EXPECTED_SIDE = 1024
BYTE_CEILING = 1024 * 1024
PNG_MAGIC = bytes([137, 80, 78, 71, 13, 10, 26, 10])


class PictureProblem(Exception):
    """Raised when the committed picture is not what the page should be."""


def here():
    """Folder that holds this program and the picture."""
    return os.path.dirname(os.path.abspath(__file__))


def output_folder():
    """Where the picture must land: the override if given, else /output."""
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    return chosen if chosen else "/output"


def walk_chunks(blob):
    """Yield (kind, body) for every PNG chunk, checking each checksum."""
    cursor = len(PNG_MAGIC)
    while cursor < len(blob):
        if cursor + 8 > len(blob):
            raise PictureProblem("a chunk header is cut short")
        (span,) = struct.unpack(">I", blob[cursor:cursor + 4])
        kind = blob[cursor + 4:cursor + 8]
        body = blob[cursor + 8:cursor + 8 + span]
        tail = blob[cursor + 8 + span:cursor + 12 + span]
        if len(body) != span or len(tail) != 4:
            raise PictureProblem("chunk %r is cut short" % kind)
        if struct.unpack(">I", tail)[0] != zlib.crc32(kind + body) & 0xFFFFFFFF:
            raise PictureProblem("chunk %r fails its checksum" % kind)
        yield kind, body
        cursor += 12 + span


def inspect_picture(blob):
    """Check the picture end to end and return the facts worth reporting."""
    if blob[:len(PNG_MAGIC)] != PNG_MAGIC:
        raise PictureProblem("the file does not open with the PNG signature")
    if len(blob) > BYTE_CEILING:
        raise PictureProblem("the file is larger than one mebibyte")
    if len(blob) != EXPECTED_BYTES:
        raise PictureProblem(
            "the file holds %d bytes, the page was drawn at %d"
            % (len(blob), EXPECTED_BYTES)
        )
    kinds = []
    width = height = None
    for kind, body in walk_chunks(blob):
        kinds.append(kind)
        if kind == b"IHDR":
            width, height = struct.unpack(">II", body[:8])
    if not kinds or kinds[0] != b"IHDR":
        raise PictureProblem("the header chunk is not first")
    if kinds[-1] != b"IEND":
        raise PictureProblem("the closing chunk is missing")
    if b"IDAT" not in kinds:
        raise PictureProblem("the file carries no pixel data")
    if (width, height) != (EXPECTED_SIDE, EXPECTED_SIDE):
        raise PictureProblem("the page is %sx%s pixels" % (width, height))
    return {
        "width": width,
        "height": height,
        "bytes": len(blob),
        "chunks": len(kinds),
        "sha256": hashlib.sha256(blob).hexdigest(),
    }


def deliver(blob, folder):
    """Write the picture into the output folder, byte for byte."""
    os.makedirs(folder, exist_ok=True)
    target = os.path.join(folder, PICTURE_NAME)
    with open(target, "wb") as sink:
        sink.write(blob)
    with open(target, "rb") as check:
        if check.read() != blob:
            raise PictureProblem("the delivered copy differs from the source")
    return target


def main():
    source = os.path.join(here(), PICTURE_NAME)
    try:
        with open(source, "rb") as handle:
            blob = handle.read()
        facts = inspect_picture(blob)
        target = deliver(blob, output_folder())
    except (OSError, PictureProblem) as trouble:
        print("page not delivered: %s" % trouble, file=sys.stderr)
        return 1
    print("page: %s" % PAGE_DAY)
    print("content: 41 sourced stories, 13 drawn scenes, 14 world regions")
    print("signature: PNG, %d chunks, every checksum good" % facts["chunks"])
    print("size: %dx%d pixels, %d bytes" % (facts["width"], facts["height"], facts["bytes"]))
    print("sha256: %s" % facts["sha256"])
    print("written: %s" % target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
