"""Writes the suite's families into ``../cases/`` and its disputed cases into ``../disputed/``.

usage: write_cases.py [--check]

Every answer is computed here twice, by two means that share no code. The verdict and the octets
are Python's own codecs' (``binascii.a2b_base64`` in strict mode, ``base64.b32decode``,
``base64.b16decode``), which read RFC 4648; the text written is Python's encoders'. The reason and
the index are this file's ``scan``, written from the rules ``../cases/README.md`` states. A case is
written only where the two agree on the verdict and the octets; a disagreement stops the writer,
since one of them is wrong.

A length is counted in code points (the contract's rule). A text whose answer would differ if its
length were counted in UTF-16 units, as a Java or a JavaScript port counts it, is written to
``../disputed/`` rather than to the suite, with both answers.

``--check`` writes nothing, and exits 1 if a file differs from what this script would write.
"""

from __future__ import annotations

import base64
import binascii
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import ltr8cases as lc  # noqa: E402

FORMATS = ("base64", "base64url", "base32", "base16")
QUANTUM = {"base64": 4, "base64url": 4, "base32": 8, "base16": 2}
UPPER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
LOWER = UPPER.lower()
DIGITS = "0123456789"
ALPHABET = {
    "base64": UPPER + LOWER + DIGITS + "+/",
    "base64url": UPPER + LOWER + DIGITS + "-_",
    "base32": UPPER + "234567",
    "base16": DIGITS + "ABCDEFabcdef",
}
# The octets base32's final quantum lacks, by the length of the run of padding that ends it.
BASE32_SHORTFALL = {0: 0, 1: 1, 3: 2, 4: 3, 6: 4}

# Characters beyond ASCII the suite reads in a text, each a kind a scanner could mistake: a Latin-1
# letter, a control, a separator, a byte order mark, a fullwidth digit and letter, the replacement
# character, and two beyond the Basic Multilingual Plane.
BEYOND_ASCII = [0x80, 0xA0, 0xE9, 0x100, 0x2028, 0x3000, 0xFEFF, 0xFF10, 0xFF21, 0xFFFD, 0x1D400,
                0x1F600]  # fmt: skip


# The rules the README states, as a scan.


def scan(fmt: str, units: list[int]):
    """The answer the README's rules give a text of ``units``: ``("accepted", octets)`` or
    ``("refused", reason, index)``, the index None where the reason names none. ``units`` are the
    text's code points, or, to find the answer a port counting UTF-16 units gives, its units."""
    if len(units) % QUANTUM[fmt]:
        return ("refused", "LENGTH", None)
    if fmt in ("base64", "base64url"):
        return scan_base64(fmt, units)
    if fmt == "base32":
        return scan_base32(units)
    return scan_base16(units)


def value_of(fmt: str, c: int) -> int:
    if c >= 0x80:
        return -1
    ch = chr(c)
    if fmt == "base16":
        return int(ch, 16) if ch in ALPHABET["base16"] else -1
    return ALPHABET[fmt].find(ch) if ch in ALPHABET[fmt] else -1


def scan_base64(fmt: str, units: list[int]):
    out = bytearray()
    bits = held = 0
    for i, c in enumerate(units):
        v = value_of(fmt, c)
        if v >= 0:
            bits = bits << 6 | v
            held += 1
            if held == 4:
                out += bytes([bits >> 16 & 0xFF, bits >> 8 & 0xFF, bits & 0xFF])
                bits = held = 0
            continue
        if c != ord("="):
            return ("refused", "CHARACTER", i)
        if held == 3:
            end = i + 1
            out += bytes([bits >> 10 & 0xFF, bits >> 2 & 0xFF])
        elif held == 2 and units[i + 1] == ord("="):
            end = i + 2
            out += bytes([bits >> 4 & 0xFF])
        else:
            return ("refused", "PADDING", i)
        return ("accepted", bytes(out)) if end == len(units) else ("refused", "TRAILING", end)
    return ("accepted", bytes(out))


def scan_base32(units: list[int]):
    end = len(units)
    while end > 0 and units[end - 1] == ord("="):
        end -= 1
    pads = len(units) - end
    if pads not in BASE32_SHORTFALL:
        return ("refused", "PADDING", end)
    out = bytearray()
    bits = held = 0
    for i in range(end):
        v = value_of("base32", units[i])
        if v < 0:
            return ("refused", "CHARACTER", i)
        bits = bits << 5 | v
        held += 5
        if held >= 8:
            held -= 8
            out.append(bits >> held & 0xFF)
            bits &= (1 << held) - 1
    return ("accepted", bytes(out))


def scan_base16(units: list[int]):
    out = bytearray()
    for i in range(0, len(units), 2):
        high, low = value_of("base16", units[i]), value_of("base16", units[i + 1])
        if high < 0 or low < 0:
            return ("refused", "CHARACTER", i if high < 0 else i + 1)
        out.append(high << 4 | low)
    return ("accepted", bytes(out))


# Python's codecs: the verdict and the octets, read by code that shares nothing with the scan.


def independent(fmt: str, text: str) -> bytes | None:
    if any(ord(c) > 0x7F for c in text):
        return None
    data = text.encode("ascii")
    try:
        if fmt == "base64":
            return binascii.a2b_base64(data, strict_mode=True)
        if fmt == "base64url":
            if b"+" in data or b"/" in data:
                return None
            return binascii.a2b_base64(data.translate(bytes.maketrans(b"-_", b"+/")), strict_mode=True)
        if fmt == "base32":
            return base64.b32decode(data)
        return base64.b16decode(data, casefold=True)
    except (binascii.Error, ValueError):
        return None


def encoded(fmt: str, octets: bytes) -> str:
    if fmt == "base64":
        return base64.b64encode(octets).decode("ascii")
    if fmt == "base64url":
        return base64.urlsafe_b64encode(octets).decode("ascii")
    if fmt == "base32":
        return base64.b32encode(octets).decode("ascii")
    return base64.b16encode(octets).decode("ascii").lower()


def utf16_units(cps: list[int]) -> list[int]:
    units = []
    for c in cps:
        if c > 0xFFFF:
            c -= 0x10000
            units += [0xD800 + (c >> 10), 0xDC00 + (c & 0x3FF)]
        else:
            units.append(c)
    return units


def code_point_index(cps: list[int], unit_index: int) -> int:
    count = units = 0
    for c in cps:
        if units >= unit_index:
            break
        units += 2 if c > 0xFFFF else 1
        count += 1
    return count


# Cases


class Writer:
    """Collects the cases of the suite and the disputed ones, each answer computed as the module's
    docstring says."""

    def __init__(self):
        self.families: list[lc.Family] = []
        self.disputed: dict[str, list[dict]] = {}
        self.counters: dict[str, int] = {}

    def family(self, name: str, about: str) -> list[dict]:
        cases: list[dict] = []
        self.families.append(lc.Family(name, about, cases))
        return cases

    def next_id(self, family: str, group: str) -> str:
        key = f"{family}.{group}"
        self.counters[key] = self.counters.get(key, 0) + 1
        return f"{key}.{self.counters[key]}"

    def read(self, cases: list[dict], family: str, group: str, fmt: str, text, options=None) -> dict:
        cps = lc.code_points(text)
        answer = scan(fmt, cps)
        verdict = independent(fmt, "".join(map(chr, cps)))
        octets = answer[1] if answer[0] == "accepted" else None
        if (verdict is None) != (octets is None) or (octets is not None and verdict != octets):
            raise SystemExit(f"{fmt} {text!r}: the scan answers {answer}, Python's codec {verdict!r}")
        case = {"id": self.next_id(family, group), "format": fmt}
        if options:
            case["options"] = options
        case["input"] = lc.text(text)
        broken = constraint(options or {}, len(octets)) if octets is not None else None
        if octets is None:
            refused = {"reason": answer[1]}
            if answer[2] is not None:
                refused["index"] = answer[2]
            case["refused"] = refused
        elif broken:
            case["refused"] = {"constraint": broken}
        else:
            case["accepted"] = octets.hex()
            case["written"] = encoded(fmt, octets)
        other = scan(fmt, utf16_units(cps))
        if other[0] == "refused" and other[2] is not None:
            other = (other[0], other[1], code_point_index(cps, other[2]))
        if other != answer:
            unit = other[1] if other[0] == "refused" else "accepted"
            index = f" at code point {other[2]}" if other[0] == "refused" and other[2] is not None else ""
            case["dispute"] = (
                f"The contract counts the text's length in code points ({len(cps)}), and the answer is"
                f" the case's. Counted in UTF-16 units ({len(utf16_units(cps))}), as the Java module"
                f" counts it, the answer is {unit}{index}. RFC 4648 settles neither: every character"
                " beyond ASCII is outside each alphabet (section 3.3), and both answers refuse."
            )
            self.disputed.setdefault(family, []).append(case)
        else:
            cases.append(case)
        return case


def constraint(options: dict, count: int) -> str | None:
    if "min_length" in options and count < options["min_length"]:
        return "min_length"
    if "max_length" in options and count > options["max_length"]:
        return "max_length"
    if "length" in options and count != options["length"]:
        return "length"
    return None


def builds(options: dict) -> bool:
    lo, hi, exact = options.get("min_length"), options.get("max_length"), options.get("length")
    if any(v is not None and v < 0 for v in (lo, hi, exact)):
        return False
    if lo is not None and hi is not None and lo > hi:
        return False
    if exact is not None and lo is not None and exact < lo:
        return False
    return not (exact is not None and hi is not None and exact > hi)


def families() -> tuple[list[lc.Family], list[lc.Family]]:
    w = Writer()
    rfc_vectors(w)
    alphabets(w)
    beyond_ascii(w)
    lengths(w)
    padding(w)
    first_fault(w)
    octets(w)
    trailing_bits(w)
    options(w)
    test_tables(w)
    sampled(w)
    disputed = [lc.Family(name, f"The cases of {name} whose answer turns on the unit a length is"
                          " counted in.", cases) for name, cases in w.disputed.items()]  # fmt: skip
    return w.families, disputed


def rfc_vectors(w: Writer) -> None:
    cases = w.family("rfc-vectors", "RFC 4648 section 10's test vectors, read and written in each"
                     " encoding, base64url taking base64's, base16 read in upper case as written there.")
    vectors = {
        "base64": ["", "Zg==", "Zm8=", "Zm9v", "Zm9vYg==", "Zm9vYmE=", "Zm9vYmFy"],
        "base32": ["", "MY======", "MZXQ====", "MZXW6===", "MZXW6YQ=", "MZXW6YTB", "MZXW6YTBOI======"],
        "base16": ["", "66", "666F", "666F6F", "666F6F62", "666F6F6261", "666F6F626172"],
    }
    vectors["base64url"] = vectors["base64"]
    for fmt in FORMATS:
        for i, text in enumerate(vectors[fmt]):
            case = w.read(cases, "rfc-vectors", fmt, fmt, text)
            assert case["accepted"] == b"foobar"[:i].hex(), case


def alphabets(w: Writer) -> None:
    cases = w.family("alphabets", "Every ASCII character in a quantum of each encoding: each of the"
                     " alphabet read to its value, and each other refused where it stands.")
    for fmt in FORMATS:
        q = QUANTUM[fmt]
        for c in ALPHABET[fmt]:
            w.read(cases, "alphabets", f"{fmt}.in", fmt, (c * q) if fmt != "base32" else c * 8)
        for code in range(0x80):
            c = chr(code)
            if c in ALPHABET[fmt] or c == "=":
                continue
            stem = {"base64": "TWFu", "base64url": "TWFu", "base32": "MZXW6YTB", "base16": "4d61"}[fmt]
            w.read(cases, "alphabets", f"{fmt}.out", fmt, stem[:1] + c + stem[2:])
        for i, c in enumerate(ALPHABET[fmt]):
            # A character of the alphabet as the last of a quantum, before the next.
            stem = {"base64": "TWF", "base64url": "TWF", "base32": "MZXW6YT", "base16": "4"}[fmt]
            if i % 4 == 0:
                w.read(cases, "alphabets", f"{fmt}.last", fmt, stem + c)


def beyond_ascii(w: Writer) -> None:
    cases = w.family("beyond-ascii", "Characters beyond ASCII, each in each place of a quantum,"
                     " refused at the character, the length counted in code points.")
    stems = {"base64": "TWFu", "base64url": "TWFu", "base32": "MZXW6YTB", "base16": "4d61"}
    for fmt in FORMATS:
        stem = stems[fmt]
        for c in BEYOND_ASCII:
            for at in range(len(stem)):
                w.read(cases, "beyond-ascii", fmt, fmt, stem[:at] + chr(c) + stem[at + 1 :])
            # The character added rather than put in place: refused for its length in code points.
            w.read(cases, "beyond-ascii", f"{fmt}.added", fmt, stem + chr(c))


def lengths(w: Writer) -> None:
    cases = w.family("lengths", "Texts of every length to three quanta and one more, judged for"
                     " their length before any character.")
    fill = {"base64": "TWFuTWFuTWFuTWFu", "base64url": "TWFuTWFuTWFuTWFu",
            "base32": "MZXW6YTBMZXW6YTBMZXW6YTBMZXW6YTB", "base16": "4d614d61"}  # fmt: skip
    for fmt in FORMATS:
        for n in range(3 * QUANTUM[fmt] + 2):
            w.read(cases, "lengths", fmt, fmt, fill[fmt][:n])
        # A character outside the alphabet in a text of the wrong length: the length is judged first.
        w.read(cases, "lengths", f"{fmt}.first", fmt, "$" * (QUANTUM[fmt] + 1))
        w.read(cases, "lengths", f"{fmt}.space", fmt, fill[fmt][: QUANTUM[fmt]] + " ")


def padding(w: Writer) -> None:
    cases = w.family("padding", "The pad character in every place of a final quantum and of one"
                     " before it, alone and in runs, in base64, base64url and base32.")
    for fmt in ("base64", "base64url"):
        data = "TWFu"
        for at in range(4):
            for run in range(1, 5 - at):
                quantum = data[:at] + "=" * run + data[at + run :]
                w.read(cases, "padding", f"{fmt}.last", fmt, quantum)
                w.read(cases, "padding", f"{fmt}.second-last", fmt, quantum + "TWFu")
                w.read(cases, "padding", f"{fmt}.after", fmt, "TWFu" + quantum)
        for text in ["TQ==", "TWE=", "TQ==TQ==", "TWE=TWE=", "TQ===", "TQ=====", "TWE====A", "TQ==A===",
                     "TWE=A===", "TQ=A", "TQ=" + "A", "TWE=", "====", "========", "TW==TWFu", "TWE=TWFu"]:
            w.read(cases, "padding", f"{fmt}.runs", fmt, text)
    for pads in range(9):
        data = "MZXW6YTB"[: 8 - pads] + "=" * pads
        w.read(cases, "padding", "base32.run", "base32", data)
        w.read(cases, "padding", "base32.run-after", "base32", "MZXW6YTB" + data)
        w.read(cases, "padding", "base32.run-before", "base32", data + "MZXW6YTB")
    for text in ["MZ=W6YTB", "M=XW6YTB", "MZXW6YT=", "MZXW6Y=B", "MY======MZXW6YTB", "MY=====A",
                 "MZXW6YTB========", "MZXW6YTBMY======", "========MZXW6YTB", "M=======", "MZXQ====",
                 "MZXW6===", "MZXW6YQ=", "MZXW====", "MZX=====", "MZXW6Y==", "MZXW6YT="]:
        w.read(cases, "padding", "base32.runs", "base32", text)
    for text in ["4d==", "4d61====", "=4", "4=", "=="]:
        w.read(cases, "padding", "base16", "base16", text)


def first_fault(w: Writer) -> None:
    cases = w.family("first-fault", "Texts holding two faults, refused for the one the README judges"
                     " first: the length, then in base32 the run of padding, then from the left.")
    texts = {
        "base64": ["$WF=", "TW=$", "T=$$", "$===", "TWE=$$$$", "TQ==$$$$", "TQ=$TWFu", "TW$=TQ==",
                   "TWFu$WF=", "-_+/", "+/-_", "TWFu=$$$"],
        "base64url": ["$WF=", "TW=$", "+/-_", "-_+/", "TQ==+/+/", "T===+/+/"],
        "base32": ["$=======", "my======", "$Y======", "MZ$=====", "M$======", "$$$$$$$=",
                   "MZXW6Y$=", "MZXW6Y==", "my====== ", "MZXW6YTB========"],
        "base16": ["zz", "az", "za", "z", "zzz", "0g0g", "g000"],
    }
    for fmt, items in texts.items():
        for text in items:
            w.read(cases, "first-fault", fmt, fmt, text)


def octets(w: Writer) -> None:
    cases = w.family("octets", "Octets of every value and of each length to twenty, written and"
                     " read back, the text written by Python's encoders.")
    rng = random.Random(4648)
    for fmt in FORMATS:
        values = range(256) if fmt in ("base64", "base16") else range(0, 256, 5)
        for v in values:
            w.read(cases, "octets", f"{fmt}.one", fmt, encoded(fmt, bytes([v])))
        for n in range(21):
            data = bytes(rng.randrange(256) for _ in range(n))
            w.read(cases, "octets", f"{fmt}.length", fmt, encoded(fmt, data))
        for data in [b"\x00" * 7, b"\xff" * 7, bytes(range(256)), bytes(range(255, -1, -1)) * 4]:
            w.read(cases, "octets", f"{fmt}.run", fmt, encoded(fmt, data))
            if fmt == "base16":
                w.read(cases, "octets", f"{fmt}.upper", fmt, encoded(fmt, data).upper())
    for text in ["DEADbeef", "dEaDbEeF", "0aA0", "fF"]:
        w.read(cases, "octets", "base16.mixed", "base16", text)


def trailing_bits(w: Writer) -> None:
    cases = w.family("choice-trailing-bits", "Final characters whose bits beyond the last octet are"
                     " not zero, accepted and written back with them zero, a choice RFC 4648 section"
                     " 3.5 leaves to a decoder.")
    for fmt in ("base64", "base64url"):
        for last in ALPHABET[fmt][:16]:
            w.read(cases, "choice-trailing-bits", f"{fmt}.one", fmt, "T" + last + "==")
        for last in ALPHABET[fmt][:8]:
            w.read(cases, "choice-trailing-bits", f"{fmt}.two", fmt, "TW" + last + "=")
        w.read(cases, "choice-trailing-bits", f"{fmt}.long", fmt, "TWFuTWFuTWFuTWFuTWFuTWFuTWF/")
        w.read(cases, "choice-trailing-bits", f"{fmt}.long", fmt, "TWFuTWFuTWFuTWFuTWFuTWFuT/==")
    for text in ["MZ======", "MZ7=====", "MZXR====", "MZXQ7===", "MZXW7===", "MZXW6YR=", "MZXW6Y7=",
                 "M7======", "77======", "7777777="]:
        w.read(cases, "choice-trailing-bits", "base32", "base32", text)


def options(w: Writer) -> None:
    cases = w.family("options", "The options length, min_length and max_length, at each bound and"
                     " either side, together, and after a text refused for its syntax.")
    texts = {"base64": ["", "TQ==", "TWE=", "TWFu", "TWFuTQ==", "TWFuTWFuTWFu"],
             "base64url": ["", "TQ==", "TWFu"], "base32": ["", "MY======", "MZXW6YTB"],
             "base16": ["", "4d", "4d61", "4d616e"]}  # fmt: skip
    for fmt, items in texts.items():
        for text in items:
            for opts in [{"length": 0}, {"length": 1}, {"length": 3}, {"min_length": 1}, {"min_length": 2},
                         {"max_length": 0}, {"max_length": 2}, {"min_length": 1, "max_length": 3},
                         {"min_length": 0, "max_length": 9007199254740991}, {"length": 9007199254740991}]:
                w.read(cases, "options", fmt, fmt, text, opts)
    for fmt, text in [("base64", "TW$="), ("base64", "TWE"), ("base32", "MZXW6Y=="), ("base16", "4z"),
                      ("base64url", "+/==")]:
        for opts in [{"length": 9}, {"min_length": 9}, {"max_length": 0}]:
            w.read(cases, "options", f"{fmt}.syntax-first", fmt, text, opts)
    # Two options broken at once: min_length is judged first, then max_length, then length.
    for fmt, text, opts in [("base16", "4d", {"min_length": 2, "length": 2}),
                            ("base16", "4d616e", {"max_length": 2, "length": 2}),
                            ("base16", "", {"min_length": 1, "max_length": 3, "length": 2}),
                            ("base16", "4d616e6e", {"min_length": 1, "max_length": 3, "length": 2})]:
        w.read(cases, "options", "base16.order", fmt, text, opts)
    for fmt in FORMATS:
        for opts in [{"length": -1}, {"min_length": -1}, {"max_length": -1}, {"min_length": 3, "max_length": 2},
                     {"min_length": 3, "length": 2}, {"max_length": 3, "length": 4},
                     {"min_length": 2, "max_length": 2, "length": 3}]:
            assert not builds(opts)
            cases.append({"id": w.next_id("options", f"{fmt}.refused"), "format": fmt, "options": opts,
                          "refused": {"options": True}})


def test_tables(w: Writer) -> None:
    cases = w.family("module-tables", "The refusals the Java module's ReasonTest and TextTest state,"
                     " each answered here by Python's codecs and the README's rules.")
    table = [("base64", "TWE"), ("base64", "TWFuT"), ("base64", "TW$="), ("base64", " TWFu"),
             ("base64", "TWFu TWE"), ("base64", "TW\nF"), ("base64", "-_=="), ("base64", "TWé="),
             ("base64", "TWE=$$$$"), ("base64", "===="), ("base64", "TWFu===="), ("base64", "T==="),
             ("base64", "T=$$"), ("base64", "TW=A"), ("base64", "TW=$"), ("base64", "TQ==TWFu"),
             ("base64", "TWE=TWFu"), ("base64", "TWE====A"), ("base64url", "TWE"), ("base64url", "+/=="),
             ("base64url", "-_+="), ("base64url", "T==="), ("base64url", "-_==-_-_"), ("base32", "MY====="),
             ("base32", "MZXW6Y=="), ("base32", "M======="), ("base32", "========"),
             ("base32", "MZXW6YTB========"), ("base32", "$======="), ("base32", "my======"),
             ("base32", "MZ=W6YTB"), ("base32", "MY======MZXW6YTB"), ("base32", "MZXW6YT1"),
             ("base32", "MZXW6YTÉ"), ("base16", "abc"), ("base16", "zz"), ("base16", "az"),
             ("base16", "ab=="), ("base16", "ab cd"), ("base16", "ab c"), ("base16", "０１"),
             ("base16", "deadbeef"), ("base32", "32W353Y="), ("base64", "3q2+7w=="), ("base64url", "3q2-7w=="),
             ("base64", "TWF="), ("base64", "TR=="), ("base32", "MZ======")]  # fmt: skip
    for fmt, text in table:
        w.read(cases, "module-tables", fmt, fmt, text)


def sampled(w: Writer) -> None:
    cases = w.family("sampled", "Texts drawn at random from each alphabet, the pad character and a"
                     " few others, of lengths to 64, seeded so that every run draws the same.")
    rng = random.Random(1948)
    for fmt in FORMATS:
        others = "= $-_+/\n" + ("abc" if fmt == "base32" else "") + "é"
        for _ in range(150):
            n = rng.choice([QUANTUM[fmt] * rng.randrange(1, 17), rng.randrange(0, 65)])
            chars = [rng.choice(ALPHABET[fmt]) if rng.random() < 0.93 else rng.choice(others) for _ in range(n)]
            if rng.random() < 0.4 and fmt != "base16" and n >= 2:
                k = rng.choice([1, 2] if fmt != "base32" else [1, 3, 4, 6])
                chars[-k:] = ["="] * min(k, n)
            w.read(cases, "sampled", fmt, fmt, "".join(chars))


if __name__ == "__main__":
    lc.main_write(HERE, families)
