"""Compare observed QEMU syscall names with a pinned upstream ARM header.
This is inventory only, not a kernel emulator or compatibility verdict.
"""
import argparse
import collections
import re
from pathlib import Path

def inventory(header, trace):
    # ARM EABI header explicitly undefines several OABI-only entries.
    known = dict((name, int(number)) for name, number in re.findall(
        r"^#define\s+__NR_(\w+)\s+\(__NR_SYSCALL_BASE\+\s*(\d+)\)", header, re.M))
    for name in re.findall(r"^#undef\s+__NR_(\w+)", header, re.M):
        known.pop(name, None)
    if known.get("read") != 3 or known.get("recvmmsg") != 365:
        raise ValueError("unexpected legacy header")
    private = set(re.findall(r"^#define\s+__ARM_NR_(\w+)\s+\(__ARM_NR_BASE\+", header, re.M))
    private.discard("cmpxchg")  # kernel-private, not a public interface
    counts = collections.Counter(re.findall(r"(?m)^\s*\d+\s+([A-Za-z_][\w]*)\(", trace))
    unknown = collections.Counter(re.findall(r"Unknown syscall\s+(\d+)", trace))
    if not counts:
        raise ValueError("no syscall trace recognized")
    print("STATUS\tNAME\tOBSERVATIONS")
    for name, count in sorted(counts.items()):
        label = ("header-listed" if name in known else
                 "ARM-private-header-listed" if name in private else "review-name-not-in-header")
        print(f"{label}\t{name}\t{count}")
    for number, count in sorted(unknown.items(), key=lambda x: int(x[0])):
        print(f"review-unknown-number\t{number}\t{count}")
    print("LIMIT: name aliases, interleaved trace lines, conditional kernel config and fallback behavior require manual review.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("header", type=Path)
    parser.add_argument("trace", type=Path)
    args = parser.parse_args()
    inventory(args.header.read_text(), args.trace.read_text(errors="replace"))
