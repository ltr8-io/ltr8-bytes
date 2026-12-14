"""Checks the suite without any port: every file and case against the contract in
``../cases/README.md`` and the formats below, the README's table of families against the files, and
that the suite and the disputed cases are as ``write_cases.py`` writes them. Exits 1 on any fault,
naming each.

usage: check.py [--cases DIR]

Given ``--cases``, it checks that directory and not the hub's, and skips the comparison with the
writer: it is how a copy with planted faults is checked.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import ltr8cases as lc  # noqa: E402
import write_cases  # noqa: E402

LENGTHS = {
    "length": lc.an_int(-lc.LARGEST),
    "min_length": lc.an_int(-lc.LARGEST),
    "max_length": lc.an_int(-lc.LARGEST),
}
SPEC = lc.Spec(
    {
        name: lc.Format(
            name,
            writes=True,
            octets=True,
            written=True,
            options=LENGTHS,
            reasons=reasons,
            constraints=frozenset(LENGTHS),
            defaults=frozenset({"max_length"}),
            value=lc.an_octet_string,
            options_refused=True,
        )
        for name, reasons in [
            ("base64", {"LENGTH": False, "CHARACTER": True, "PADDING": True, "TRAILING": True}),
            ("base64url", {"LENGTH": False, "CHARACTER": True, "PADDING": True, "TRAILING": True}),
            ("base32", {"LENGTH": False, "CHARACTER": True, "PADDING": True}),
            ("base16", {"LENGTH": False, "CHARACTER": True}),
        ]
    }
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    cases = args.cases or HERE.parent / "cases"
    lc.main_check(SPEC, cases, None if args.cases else write_cases.families)


if __name__ == "__main__":
    main()
