#!/usr/bin/env python3
"""Calculate Sony BDV-E2100 native CLI temporal credentials.

Reverse target: canonical M16.R.0257-derived bdpprog used by FrankenSony.
This tool performs calculation only. It does not connect to Frank, write RAM,
change persistent storage, or execute a CLI command.

Usage:
    python frank_cli_access_calc.py "09/14/2026 04:15:10"

The timestamp must be copied from the Sony CLI's own UTC line immediately
preceding the relevant Password: prompt.
"""

from __future__ import annotations

import argparse
from datetime import datetime

FMT = "%m/%d/%Y %H:%M:%S"

# Inverse of the accepted cli_decrypt_cmd path for an 8-hex-digit value.
# The constructed encrypted string decrypts to <rawhex> + "..". x_strtoull
# base 16 therefore consumes exactly the desired 8 hex digits and stops at '.'.
_ENC = {
    "0": "#",
    "1": "$",
    "2": "%",
    "3": "&",
    "4": "'",
    "5": "(",
    "6": ")",
    "7": "*",
    "8": "+",
    "9": ",",
    "a": "4",
    "b": "5",
    "c": "6",
    "d": "7",
    "e": "8",
    "f": "9",
}


def access3_login(dt: datetime) -> str:
    """calc_password(..., 4), accepted by initial login as access right 3."""
    y, mo, day = dt.year, dt.month, dt.day
    h, minute, sec = dt.hour, dt.minute, dt.second
    nibbles = (
        0x1,
        mo % 10,
        day % 10,
        (y // 100) % 10,
        y % 10,
        h // 10,
        minute // 10,
        sec // 10,
    )
    return "".join(f"{n:x}" for n in nibbles)


def sumtk_raw(dt: datetime) -> str:
    """calc_password(..., 6), used by x_cli_passwd(6) inside sumtk."""
    y, mo, day = dt.year, dt.month, dt.day
    h, minute, sec = dt.hour, dt.minute, dt.second
    nibbles = (
        0x4,
        sec % 10,
        minute % 10,
        h % 10,
        y % 10,
        (y // 100) % 10,
        day % 10,
        mo % 10,
    )
    return "".join(f"{n:x}" for n in nibbles)


def encode_sumtk(raw_hex: str) -> str:
    raw_hex = raw_hex.lower()
    if len(raw_hex) != 8 or any(c not in _ENC for c in raw_hex):
        raise ValueError("sumtk raw value must be exactly 8 hexadecimal digits")
    return "~A" + "".join(_ENC[c] for c in raw_hex) + "!!"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "timestamp",
        help='Sony CLI UTC timestamp, e.g. "09/14/2026 04:15:10"',
    )
    args = ap.parse_args()

    dt = datetime.strptime(args.timestamp.strip(), FMT)
    login3 = access3_login(dt)
    raw6 = sumtk_raw(dt)
    encoded6 = encode_sumtk(raw6)

    print(f"SONY_CLI_UTC={dt.strftime(FMT)}")
    print(f"ACCESS3_LOGIN={login3}")
    print(f"SUMTK_RAW_ACCESS0={raw6}")
    print(f"SUMTK_INPUT={encoded6}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
