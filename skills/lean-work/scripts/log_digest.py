#!/usr/bin/env python3
"""Bounded local log preview. Original bytes remain in the source file."""
import argparse
from collections import deque
import hashlib
import os
from pathlib import Path
import re
import sys

HIGH_SIGNAL = re.compile(r"error|fail|exception|traceback|fatal|panic|segfault|abort", re.I)
SIGNAL = re.compile(r"error|fail|exception|traceback|fatal|panic|segfault|abort|warning|passed|summary", re.I)
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)")
ASCII_CTRL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")


def _sanitize_line(raw):
    line = ANSI.sub("", raw.decode("utf-8", "replace").rstrip("\r\n"))
    if line.isascii():
        return ASCII_CTRL.sub("", line)
    return "".join(c if c.isprintable() or c == "\t" else "" for c in line)


def _clip_line(line, width):
    if len(line) <= width:
        return line
    marker = " … [line clipped; inspect source]"
    visible_width = max(1, width - len(marker))
    return line[:visible_width] + marker


def _add_candidate(bucket, number, text, first, limit):
    if number not in first and number not in bucket and len(bucket) < limit:
        bucket[number] = text


def digest(path, max_lines=60, width=240):
    if max_lines < 12 or width < 40:
        raise ValueError("max_lines must be >= 12 and width >= 40")
    path = Path(path).resolve(strict=True)
    if not path.is_file():
        raise ValueError("source must be a regular file")
    edge = min(8, max_lines // 4)
    capacity = max_lines - 2 * edge
    pool_limit = capacity + edge
    first = {}
    high_selected = {}
    other_selected = {}
    tail = deque(maxlen=edge)
    previous = deque(maxlen=2)
    following = 0
    following_high = False
    count = size = hits = 0
    sha = hashlib.sha256()

    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        for count, raw in enumerate(stream, 1):
            size += len(raw)
            sha.update(raw)
            line = _sanitize_line(raw)
            is_high = bool(HIGH_SIGNAL.search(line))
            hit = is_high or bool(SIGNAL.search(line))
            hits += int(hit)
            line = _clip_line(line, width)
            entry = (count, line)
            if count <= edge:
                first[count] = line
            tail.append(entry)
            if hit:
                target = high_selected if is_high else other_selected
                for number, text in previous:
                    _add_candidate(target, number, text, first, pool_limit)
                following = 2
                following_high = following_high or is_high
            if hit or following:
                target = high_selected if (is_high or (not hit and following_high)) else other_selected
                _add_candidate(target, count, line, first, pool_limit)
                if not hit:
                    following -= 1
                    if following == 0:
                        following_high = False
            previous.append(entry)
        after = os.fstat(stream.fileno())

    if (before.st_size, before.st_mtime_ns, before.st_ino) != (after.st_size, after.st_mtime_ns, after.st_ino):
        raise ValueError("log changed during read; wait for completion and retry")

    tail_dict = dict(tail)
    selected = {}
    for number, text in high_selected.items():
        if number not in tail_dict and len(selected) < capacity:
            selected[number] = text
    for number, text in other_selected.items():
        if number not in tail_dict and number not in selected and len(selected) < capacity:
            selected[number] = text

    chosen = {**first, **selected, **tail_dict}
    lines = [
        f"SOURCE: {path}",
        f"SHA256: {sha.hexdigest()}",
        f"INPUT: {size} bytes; {count} lines; {hits} keyword lines",
        f"SHOWN: {len(chosen)} lines; OMITTED: {count - len(chosen)} lines",
        "PREVIEW ONLY: not a test verdict; omitted/clipped diagnostics require source inspection.",
    ]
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
