"""Checks the suite without any port: every file and case against the contract in
``../cases/README.md`` and the formats below, the README's table of families against the files,
that the suite and the disputed cases are as ``write_cases.py`` writes them, and that the README's
table of choices names, row by row, exactly the cases ``write_cases.choices`` finds resting on each.
Each format is given a ``write``, the checker's own means of a write, to which the shared code
holds every ``value`` case both ways. The options of length count octets, which the shared code
cannot count, so this file counts them too: every read case's number of octets by its text's size,
the option it breaks first, and the count of its refusal. Exits 1 on any fault, naming each: the
hub's first, then the shared check's.

usage: check.py [--cases DIR]

Given ``--cases``, it checks that directory and not the hub's, and skips the comparison with the
writer and the README's choices: it is how a copy with planted faults is checked.
"""

from __future__ import annotations

import argparse
import json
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
# allow_missing_padding, of ltr8-io/ltr8-bytes#55, reads base64 and base64url; a parser of base32 or
# base16 is not made with it set.
PADDED = {**LENGTHS, write_cases.OPTION: lc.a_bool}


def marks(case: dict) -> list[str]:
    """The hub's own capability: a case whose options name allow_missing_padding."""
    options = case.get("options")
    named = isinstance(options, dict) and write_cases.OPTION in options
    return [write_cases.OPTION] if named else []


# The checker's own means of a write, and its own count of a read's octets. Each is written from the
# README apart from ``write_cases.py``, which is the first means: the alphabets as the README's
# table of formats writes them, a text spelt by packing bits by hand where the writer asks Python's
# encoders, the bounds as The options state them, and the characters of octets that are no UTF-8
# counted by the Unicode Standard's Table 3-7 where the writer asks Python's decoder.
DEFAULT_MAX = 16_777_216
GREATEST = 134_217_728
SPELLING = {
    "base64": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",
    "base64url": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_",
    "base32": "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567",
    "base16": "0123456789abcdef",
}
# The characters of a quantum, and the most `=` that end a text and are not counted.
QUANTUM = {"base64": 4, "base64url": 4, "base32": 8, "base16": 2}
ENDING = {"base64": 2, "base64url": 2, "base32": 6, "base16": 0}
TAKES_OPTION = ("base64", "base64url")
# Options a parser is not made with: no write of them is asked, and no case states this answer, so
# a ``value`` case that holds them is reported.
NO_PARSER = ("constraint", "options", None)


def maximum(options: dict) -> int:
    """The bound in force of ``max_length``: as set, else 128 MiB beside a ``length``, else
    16 MiB."""
    if "max_length" in options:
        return options["max_length"]
    return GREATEST if "length" in options else DEFAULT_MAX


def makes_parser(fmt: str, options: dict) -> bool:
    """Whether a parser of ``fmt`` is made with ``options`` (The options, Missing padding)."""
    if set(options) - {"length", "min_length", "max_length", write_cases.OPTION}:
        return False
    allow = options.get(write_cases.OPTION, False)
    if not isinstance(allow, bool) or (allow and fmt not in TAKES_OPTION):
        return False
    figures = [options[k] for k in ("length", "min_length", "max_length") if k in options]
    if any(type(f) is not int or not 0 <= f <= GREATEST for f in figures):
        return False
    least, most = options.get("min_length", 0), maximum(options)
    if least > most:
        return False
    exact = options.get("length")
    return exact is None or least <= exact <= most


def first_broken(options: dict, octets: int) -> str | None:
    """The first option of ``min_length``, ``max_length``, ``length`` that a number of octets
    breaks, or None."""
    if octets < options.get("min_length", 0):
        return "min_length"
    if octets > maximum(options):
        return "max_length"
    if "length" in options and octets != options["length"]:
        return "length"
    return None


def spelt(fmt: str, data: bytes) -> str:
    """The text a write spells for ``data``: the bits of the octets taken a character at a time,
    the last character filled with zero bits, and ``=`` to a whole quantum where the encoding
    pads."""
    width = {"base64": 6, "base64url": 6, "base32": 5, "base16": 4}[fmt]
    alphabet = SPELLING[fmt]
    bits = "".join(format(octet, "08b") for octet in data)
    bits += "0" * (-len(bits) % width)
    text = "".join(alphabet[int(bits[i : i + width], 2)] for i in range(0, len(bits), width))
    return text + "=" * (-len(text) % QUANTUM[fmt]) if ENDING[fmt] else text


def hub_write(fmt: str, value, options: dict) -> tuple:
    """What a format made with ``options`` writes for ``value``, by the checker's own means:
    ``("written", text)``, or ``("constraint", name, count)`` with the octets as the count. No value
    of octets has a writer's reason. It returns for anything it is handed."""
    if not isinstance(options, dict) or not makes_parser(fmt, options):
        return NO_PARSER
    if not isinstance(value, str) or not re.fullmatch(r"(?:[0-9a-f]{2})*", value):
        return ("reason", "no value of octets")
    data = bytes.fromhex(value)
    broken = first_broken(options, len(data))
    return ("constraint", broken, len(data)) if broken else ("written", spelt(fmt, data))


def write_of(fmt: str):
    """The ``write`` given to the shared checker for ``fmt``."""
    return lambda value, options: hub_write(fmt, value, options)


def utf8_characters(data: bytes) -> int:
    """The characters of octets as UTF-8 decodes them, by Table 3-7 of the Unicode Standard: each
    well-formed sequence one, and each maximal subpart of an ill-formed one one."""
    count = i = 0
    while i < len(data):
        lead = data[i]
        if lead < 0x80 or not 0xC2 <= lead <= 0xF4:
            follows, low, high = 0, 0, 0
        elif lead <= 0xDF:
            follows, low, high = 1, 0x80, 0xBF
        else:
            follows = 2 if lead <= 0xEF else 3
            low = {0xE0: 0xA0, 0xF0: 0x90}.get(lead, 0x80)
            high = {0xED: 0x9F, 0xF4: 0x8F}.get(lead, 0xBF)
        i += 1
        for n in range(follows):
            if i < len(data) and (low if n == 0 else 0x80) <= data[i] <= (high if n == 0 else 0xBF):
                i += 1
            else:
                break
        count += 1
    return count


def octets_by_size(case: dict) -> int | None:
    """The number of octets a read case's options judge, by its text's size: its characters, less
    the ``=`` that end it, up to as many as the encoding has, each of so many bits."""
    fmt = case.get("format")
    if fmt not in QUANTUM:
        return None
    if "input" in case:
        units = lc.code_points(case["input"])
        characters = len(units)
    elif "octets" in case and isinstance(case["octets"], str):
        try:
            data = bytes.fromhex(case["octets"])
        except ValueError:
            return None
        units, characters = list(data), utf8_characters(data)
    else:
        return None
    ending = 0
    while ending < min(ENDING[fmt], len(units)) and units[-1 - ending] == ord("="):
        ending += 1
    width = {"base64": 6, "base64url": 6, "base32": 5, "base16": 4}[fmt]
    return (characters - ending) * width // 8


def cases_of(cases_dir: Path) -> list[dict]:
    """Every case of the suite's files that parse; a file that is no JSON of a family is the shared
    check's to report."""
    out = []
    for path in lc.family_files(cases_dir) if cases_dir.is_dir() else []:
        try:
            cases = json.loads(path.read_text(encoding="utf-8"))["cases"]
        except (ValueError, KeyError, TypeError):
            continue
        out += [c for c in cases if isinstance(c, dict)] if isinstance(cases, list) else []
    return out


def length_faults(cases_dir: Path) -> list[str]:
    """Each read case against the options of length, counted here: the number of octets its text's
    size holds; a case refused for a length names the first option that number breaks, and holds
    it as its count; a case refused for a reason or accepted breaks none; and an accepted case's
    octets are that number."""
    faults = []
    for case in cases_of(cases_dir):
        held = octets_by_size(case)
        options = case.get("options", {})
        if held is None or not isinstance(options, dict):
            continue
        where = f"case {case.get('id')}"
        if not makes_parser(case["format"], options):
            continue  # parser_faults reports it, unless the case is refused for its options
        broken = first_broken(options, held)
        refused = case.get("refused")
        refused = refused if isinstance(refused, dict) else {}
        stated = refused.get("constraint")
        if stated in write_cases.LENGTHS or broken:
            if stated != broken:
                faults.append(f"{where}: {held} octets by its size break {broken}, not {stated}")
            elif refused.get("count") != held:
                faults.append(f"{where}: the count {refused.get('count')}, of {held} octets")
        accepted = case.get("accepted")
        if isinstance(accepted, str) and len(accepted) // 2 != held:
            faults.append(f"{where}: {len(accepted) // 2} octets read, and {held} by its size")
    return faults


def parser_faults(cases_dir: Path) -> list[str]:
    """Each case against the options that make a parser, judged here: a case refused for its options
    holds options that make none, and every other case options that make one."""
    faults = []
    for case in cases_of(cases_dir):
        options = case.get("options", {})
        if case.get("format") not in QUANTUM or not isinstance(options, dict):
            continue
        refused = case.get("refused") == {"options": True}
        if refused == makes_parser(case["format"], options):
            made = "make a parser" if refused else "make no parser"
            faults.append(
                f"case {case.get('id')}: refused for its options, which {made}"
                if refused
                else f"case {case.get('id')}: answered under options, which {made}"
            )
    return faults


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


SPEC = lc.Spec(
    {
        name: lc.Format(
            name,
            writes=True,
            octets=True,
            written=True,
            options=PADDED,
            reasons=reasons,
            constraints=frozenset(LENGTHS),
            defaults=frozenset({"max_length"}),
            # The three count the octets, the value's own unit, and not the text's code points.
            value_lengths=frozenset(LENGTHS),
            value=lc.an_octet_string,
            options_refused=True,
            write=write_of(name),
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


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    cases = args.cases or HERE.parent / "cases"
    faults = length_faults(cases) + parser_faults(cases)
    if not args.cases:
        faults += choice_faults(cases / "README.md")
    for fault in faults[:100]:
        print(fault)
    if len(faults) > 100:
        print(f"... and {len(faults) - 100} more of the hub's")
    # The shared check runs whatever the hub's found, so that each fault of either is named.
    # Given the hub's faults, its last line counts them with its own.
    try:
        lc.main_check(SPEC, cases, None if args.cases else write_cases.families, faults)
    except SystemExit as e:
        status = e.code
    else:
        status = 0
    sys.exit(1 if faults or status else 0)


if __name__ == "__main__":
    main()
