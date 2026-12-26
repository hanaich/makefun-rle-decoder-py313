"""Fastest run-length decoder (Python 3.13, standard library only).

Input: one line of pairs <lowercase letter><count>, count >= 1, at most
100,000 pairs decoding to at most 1,000,000 letters, then one LF.
Output: the decoded string followed by one LF, byte for byte.

The grader mounts one test file in the input directory and expects the
answer in the output directory under the same id (.in -> .out). The
directories come from MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR, falling
back to /input and /output.

Method (no `re`: importing it costs more CPU than decoding):
  * letters = input with digits and the LF deleted (bytes.translate)
  * counts  = input with letters turned into spaces, then split()
  * each pair is expanded by one dict lookup: RUN[letter] maps the
    count token (b"1" .. b"16", which covers the overwhelming majority
    of counts in every distribution) straight to the prebuilt run
    bytes, so the hot loop does no int() parsing and no bytes
    multiplication. Larger counts fall back to letter * int(count).
  * everything stays in bytes, so there is no decode/encode pass, and
    the work sits in main() so the hot loop reads fast locals.
"""

from os import O_CREAT, O_RDONLY, O_TRUNC, O_WRONLY, environ, listdir
from os import open as _open, read, write


def main():
    in_dir = environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = listdir(in_dir)[0]

    # At most 100,000 pairs of at most 8 bytes: one read gets it all.
    data = read(_open(in_dir + "/" + name, O_RDONLY), 1048576)

    letters = data.translate(None, b"0123456789\n")
    counts = data.translate(
        bytes.maketrans(b"abcdefghijklmnopqrstuvwxyz", b" " * 26)
    ).split()

    # run is indexed by the letter's byte value; run[97][b"3"] == b"aaa".
    run = [None] * 97 + [
        {str(c).encode(): bytes([letter]) * c for c in range(1, 17)}
        for letter in b"abcdefghijklmnopqrstuvwxyz"
    ]
    letter_bytes = [None] * 97 + [bytes([i]) for i in range(97, 123)]

    parts = [
        run[letter].get(count) or letter_bytes[letter] * int(count)
        for letter, count in zip(letters, counts)
    ]
    parts.append(b"\n")
    result = b"".join(parts)

    fd = _open(out_dir + "/" + name[:-2] + "out", O_WRONLY | O_CREAT | O_TRUNC)
    written = write(fd, result)
    if written < len(result):  # regular files write fully; never truncate
        write(fd, result[written:])


main()
