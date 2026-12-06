"""Saturday 5 December 2026 on one page.

The picture is entry.png, stored next to this file. This program hands it
to the grader unchanged, after confirming it is the page described in the
README: a complete PNG, 1024 x 1024, no larger than 1 MiB, matching the
recorded SHA-256 digest.

Runs on Python 3.13 with the standard library alone and never touches the
network.

Try it locally:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import hashlib
import os
import struct
import sys
import zlib

DAY = "Saturday 5 December 2026"
PICTURE = "entry.png"
DIGEST = "d88b4a4a91d68daa35868d42adbcb7ccb820319afef413e3eec044b4d59eb6cd"
EDGE = 1024
BYTE_CAP = 1 << 20
SIGNATURE = bytes([137, 80, 78, 71, 13, 10, 26, 10])

# A plain-words description of the page for anyone reading the source.
ABOUT = """
Newspaper-style page dated Saturday 5 December 2026.
Leads: The Gambia votes as Barrow seeks a third term; Bitcoin plunges
13.8% to about $41,400; a Russian barrage kills four and Ukraine cuts
power all day.
Illustrated cards: Fujian tunnel truck fire kills 26; hostages held at
the Reko Diq mine camp; SpiceJet grounds flights for six days; the Fort
Hood gunman executed by firing squad; the 24th Doha Forum opens;
a recount keeps Wairarapa with Labour; Bolivia's diesel strike grinds
on; KwaZulu-Natal warned of 6 m waves; seven nations book Brazil 2027
places; Japan wins five golds at the Tokyo Grand Slam.
Also: twenty-seven one-line briefs, a pin map, a UTC strip, a numbers
strip and a DATE CHECK box naming events of other days that were left out.
"""


class Rejected(ValueError):
    """entry.png is missing, damaged or not the recorded page."""


def walk(data):
    """Return the list of PNG chunk names, verifying every checksum."""
    if not data.startswith(SIGNATURE):
        raise Rejected("the file does not start with the PNG signature")
    names = []
    at = len(SIGNATURE)
    total = len(data)
    while at < total:
        if total - at < 12:
            raise Rejected("a chunk is truncated")
        length, name = struct.unpack_from(">I4s", data, at)
        stop = at + 8 + length
        if stop + 4 > total:
            raise Rejected("a chunk runs past the end of the file")
        payload = data[at + 8:stop]
        (crc,) = struct.unpack_from(">I", data, stop)
        if crc != zlib.crc32(name + payload) & 0xFFFFFFFF:
            raise Rejected("checksum mismatch in " + name.decode("ascii", "replace"))
        if not names:
            if name != b"IHDR":
                raise Rejected("the first chunk must be IHDR")
            wide, tall = struct.unpack_from(">II", payload, 0)
            if wide != EDGE or tall != EDGE:
                raise Rejected("the picture is %d x %d" % (wide, tall))
        names.append(name)
        at = stop + 4
    return names


def verify(data):
    if len(data) > BYTE_CAP:
        raise Rejected("%d bytes is over the 1 MiB limit" % len(data))
    names = walk(data)
    if names[-1:] != [b"IEND"]:
        raise Rejected("the file does not end with IEND")
    if b"IDAT" not in names:
        raise Rejected("the file holds no pixel data")
    found = hashlib.sha256(data).hexdigest()
    if found != DIGEST:
        raise Rejected("digest %s is not the recorded one" % found)


def run():
    source = os.path.join(os.path.dirname(os.path.abspath(__file__)), PICTURE)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        with open(source, "rb") as stream:
            data = stream.read()
        verify(data)
    except (OSError, Rejected) as why:
        sys.stderr.write("not delivered: %s\n" % why)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, PICTURE), "wb") as stream:
        stream.write(data)
    sys.stdout.write("%s delivered: %d bytes\n" % (DAY, len(data)))
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
