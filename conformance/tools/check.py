"""Checks the suite without any port: every file and case against the contract in
``../cases/README.md`` and the formats below, the README's table of families against the files,
that the suite and the disputed cases are as ``write_cases.py`` writes them, and that the README's
table of choices names, row by row, exactly the cases ``write_cases.choices`` finds resting on each.
Exits 1 on any fault, naming each.

usage: check.py [--cases DIR]

Given ``--cases``, it checks that directory and not the hub's, and skips the comparison with the
writer: it is how a copy with planted faults is checked.
"""

from __future__ import annotations

import argparse
import re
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
# allow_missing_padding, of ltr8-io/ltr8-bytes#55, is an option of base64 and base64url alone.
PADDED = {**LENGTHS, write_cases.OPTION: lc.a_bool}


def marks(case: dict) -> list[str]:
    """The hub's own capability: a case whose options name allow_missing_padding."""
    options = case.get("options")
    named = isinstance(options, dict) and write_cases.OPTION in options
    return [write_cases.OPTION] if named else []


SPEC = lc.Spec(
    {
        name: lc.Format(
            name,
            writes=True,
            octets=True,
            written=True,
            options=PADDED if name in write_cases.UNPADDED else LENGTHS,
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
    },
    marks=marks,
)


def choice_faults(readme: Path) -> list[str]:
    """The README's table of choices against the ids each choice decides, row by row in the order
    of ``write_cases.CHOICES``."""
    rows: list[list[str]] = []
    within = False
    for line in readme.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            within = line == lc.CHOICES
        if within and line.startswith("| ") and not set(line) <= set("|- "):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells[-1] != "Cases":
                rows.append(re.findall(r"`([^`]+)`", cells[-1]))
    found = write_cases.choices(write_cases.families()[0])
    if len(rows) != len(found):
        return [f"README.md: {len(rows)} choices listed, not {len(found)}"]
    return [
        f"README.md: the choice {name} names {sorted(set(listed) ^ set(ids))[:10]} wrongly"
        for listed, (name, ids) in zip(rows, found.items(), strict=True)
        if listed != ids
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    cases = args.cases or HERE.parent / "cases"
    if not args.cases:
        faults = choice_faults(cases / "README.md")
        for fault in faults:
            print(fault)
        if faults:
            sys.exit(1)
    lc.main_check(SPEC, cases, None if args.cases else write_cases.families)


if __name__ == "__main__":
    main()
