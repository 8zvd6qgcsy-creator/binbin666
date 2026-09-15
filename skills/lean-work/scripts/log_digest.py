#!/usr/bin/env python3
"""Bounded local log preview. Original bytes remain in the source file."""
import argparse
from collections import deque
import hashlib
from pathlib import Path
import re
import sys

SIGNAL = re.compile(r"error|fail|exception|traceback|warning|fatal|passed|summary", re.I)
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")


def digest(path, max_lines=60, width=240):
    if max_lines < 12 or width < 40:
        raise ValueError("max_lines must be >= 12 and width >= 40")
    path = Path(path).resolve(strict=True)
    if not path.is_file():
        raise ValueError("source must be a regular file")
    edge = min(8, max_lines // 4)
    capacity = max_lines - 2 * edge
    first, selected = {}, {}
    tail = deque(maxlen=edge)
    previous = deque(maxlen=2)
    following = 0
    count = size = hits = 0
    sha = hashlib.sha256()
    before = path.stat()
    with path.open("rb") as stream:
        for count, raw in enumerate(stream, 1):
            size += len(raw)
            sha.update(raw)
            line = ANSI.sub("", raw.decode("utf-8", "replace").rstrip("\r\n"))
            line = "".join(c if c.isprintable() or c == "\t" else "�" for c in line)
            hit = bool(SIGNAL.search(line))
            hits += int(hit)
            if len(line) > width:
                line = line[:width] + " … [line clipped; inspect source]"
            entry = (count, line)
            if count <= edge:
                first[count] = line
            tail.append(entry)
            if hit:
                for number, text in previous:
                    if number not in first and len(selected) < capacity:
                        selected[number] = text
                following = 2
            if hit or following:
                if count not in first and len(selected) < capacity:
                    selected[count] = line
                if not hit:
                    following -= 1
            previous.append(entry)
    after = path.stat()
    if (before.st_size, before.st_mtime_ns, before.st_ino) != (after.st_size, after.st_mtime_ns, after.st_ino):
        raise ValueError("log changed during read; wait for completion and retry")
    chosen = {**first, **selected, **dict(tail)}
    lines = [f"SOURCE: {path}", f"SHA256: {sha.hexdigest()}",
             f"INPUT: {size} bytes; {count} lines; {hits} keyword lines",
             f"SHOWN: {len(chosen)} lines; OMITTED: {count - len(chosen)} lines",
             "PREVIEW ONLY: not a test verdict; omitted/clipped diagnostics require source inspection."]
    last = 0
    for number in sorted(chosen):
        if number > last + 1:
            lines.append(f"… omitted lines {last + 1}-{number - 1}")
        lines.append(f"{number}: {chosen[number]}")
        last = number
    preview = "\n".join(lines) + "\n"
    shown_bytes = len(preview.encode("utf-8"))
    return preview + f"PREVIEW_BYTES_BEFORE_THIS_FOOTER: {shown_bytes}; input bytes: {size}; not token/quota savings.\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--max-lines", type=int, default=60)
    parser.add_argument("--width", type=int, default=240)
    args = parser.parse_args()
    try:
        sys.stdout.write(digest(args.log, args.max_lines, args.width))
    except (OSError, ValueError) as exc:
        parser.exit(2, f"log-digest: {exc}\n")


if __name__ == "__main__":
    main()
