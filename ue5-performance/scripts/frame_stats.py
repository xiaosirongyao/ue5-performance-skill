#!/usr/bin/env python3
"""Report frame times in milliseconds from an uncompressed CSV. Read-only, offline."""

import argparse
import csv
import math
from itertools import takewhile
import statistics
import sys
from pathlib import Path


def read_frames(stream, column="FrameTime", phase=None):
    """Yield (one-based data row, milliseconds), retaining the original row index."""
    # UE event lists at map entry can exceed the default 128 KiB per field.
    csv.field_size_limit(max(csv.field_size_limit(), 16 * 1024 * 1024))
    # The final UE metadata line can contain non-CSV quoting. Exclude it before parsing.
    lines = takewhile(lambda line: not line.startswith("[HasHeaderRowAtEnd],"), stream)
    reader = csv.reader(lines, strict=True)
    header = next(reader, [])
    fields = [field.strip().casefold() for field in header]

    def index(name):
        field = name.strip().casefold()
        if not field or fields.count(field) != 1:
            raise ValueError(f"Expected exactly one {name!r} column. Check --column and units.")
        return fields.index(field)

    value_index = index(column)
    phase_index = index("Phase") if phase is not None else None
    ordinal = 0
    for row in reader:
        if not row or row[:len(header)] == header:
            continue
        ordinal += 1
        if len(row) <= value_index or (phase_index is not None and len(row) <= phase_index):
            raise ValueError(f"Truncated row {ordinal}")
        if phase_index is not None and row[phase_index].strip() != phase:
            continue
        try:
            value = float(row[value_index])
        except ValueError:
            raise ValueError(f"Invalid milliseconds at row {ordinal}") from None
        if not math.isfinite(value) or value <= 0:
            raise ValueError(f"Expected finite, positive milliseconds at row {ordinal}")
        yield ordinal, value


def summarize(frames, fps):
    if not math.isfinite(fps) or fps <= 0:
        raise ValueError("--fps must be finite and positive")
    samples = list(frames)
    if not samples:
        raise ValueError("No matching frame samples")
    values = sorted(x for _, x in samples)
    n = len(values)
    limit = 1000.0 / fps
    mean_ms = statistics.mean(values)
    peak_row, peak = max(samples, key=lambda pair: pair[1])

    # Nearest index, with ties rounded up. Matches the source captures.
    def percentile(p):
        return values[((n - 1) * p + 50) // 100]

    return {
        "n": n,
        "mean_ms": mean_ms,
        "mean_fps": 1000.0 / mean_ms,
        "median": statistics.median(values),
        "p95": percentile(95),
        "p99": percentile(99),
        "peak": peak,
        "peak_row": peak_row,
        "over": sum(x > limit for x in values),
        "budget": limit,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, nargs="+", help="One or more UTF-8 CSV files")
    parser.add_argument("--column", default="FrameTime", help="Frame interval column in ms")
    parser.add_argument("--phase", help="Exact value of the optional Phase column")
    parser.add_argument("--fps", type=float, default=60, help="Target frames per second")
    args = parser.parse_args()
    reports = []
    for path in args.csv:
        try:
            with path.open(encoding="utf-8-sig", newline="") as stream:
                stats = summarize(read_frames(stream, args.column, args.phase), args.fps)
        except (OSError, ValueError, csv.Error) as error:
            parser.error(f"{path.name}: {error}")
        reports.append((path, stats))
    for path, stats in reports:
        print(f"{path} | {args.phase or 'all'} | target {args.fps:g} FPS")
        print("mean={mean_ms:.4f} ms  throughput={mean_fps:.2f} FPS".format(**stats))
        print(("n={n}  median={median:.2f} ms  P95={p95:.2f} ms  P99={p99:.2f} ms\n"
               "peak={peak:.2f} ms  row={peak_row}  over budget={over}/{n} "
               "({budget:.4f} ms)").format(**stats))
        if stats["n"] < 100:
            print("Small sample. Treat tail percentiles with caution.", file=sys.stderr)

    if len(reports) == 2:
        first, second = (report for _, report in reports)
        delta = 100 * (second["mean_fps"] / first["mean_fps"] - 1)
        print(f"Throughput change (second vs first) = {delta:+.1f}%")
        print("Check workload, settings and sampling windows before comparing.")


if __name__ == "__main__":
    main()
