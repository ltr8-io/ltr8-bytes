"""Writes the suite's families into ``../cases/``.

usage: write_cases.py [--check]

Every answer is computed here twice, by two means that share no code. The verdict and the octets
are Python's own codecs' (``binascii.a2b_base64`` in strict mode, ``base64.b32decode``,
``base64.b16decode``), which read RFC 4648; the text written is Python's encoders'. The reason and
the index are this file's ``scan``, written from the rules ``../cases/README.md`` states. A case is
written only where the two agree on the verdict and the octets; a disagreement stops the writer,
since one of them is wrong.

The length of a text, a whole number of quanta, is counted in code points (the contract's rule). A
text given as octets that are no UTF-8 is scanned octet by octet, and its length is counted as the
README says, each maximal subpart of an ill-formed sequence one, as Python's ``"replace"`` decodes
it. The number of octets its options judge is ``count``'s, which is held to the codecs' octets
wherever a text is accepted.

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
DEFAULT = 2**24  # 16 MiB, the greatest number of octets where a case sets no option of it
MOST = 2**27  # 128 MiB, the greatest an option may name
# The bits a character holds, and the most `=` that end a text of the encoding.
BITS = {"base64": 6, "base64url": 6, "base32": 5, "base16": 4}
PADS = {"base64": 2, "base64url": 2, "base32": 6, "base16": 0}
# The octets base32's final quantum lacks, by the length of the run of padding that ends it.
BASE32_SHORTFALL = {0: 0, 1: 1, 3: 2, 4: 3, 6: 4}

# Characters beyond ASCII the suite reads in a text, each a kind a scanner could mistake: a Latin-1
# letter, a control, a separator, a byte order mark, a fullwidth digit and letter, the replacement
# character, and two beyond the Basic Multilingual Plane.
BEYOND_ASCII = [0x80, 0xA0, 0xE9, 0x100, 0x2028, 0x3000, 0xFEFF, 0xFF10, 0xFF21, 0xFFFD, 0x1D400,
                0x1F600]  # fmt: skip


# The rules the README states, as a scan.


def scan(fmt: str, units: list[int], characters: int):
    """The answer the README's rules give a text of ``units``: ``("accepted", octets)`` or
    ``("refused", reason, index)``, the index None where the reason names none. ``units`` are the
    text's code points, or its octets where those are no UTF-8, and ``characters`` is its length,
    each well-formed character and each maximal subpart of an ill-formed sequence one."""
    if characters % QUANTUM[fmt]:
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
    high = 0
    for i, c in enumerate(units):
        v = value_of("base16", c)
        if v < 0:
            return ("refused", "CHARACTER", i)
        if i % 2:
            out.append(high << 4 | v)
        high = v
    return ("accepted", bytes(out))


# Python's codecs: the verdict and the octets, read by code that shares nothing with the scan.


def independent(fmt: str, text: str | bytes) -> bytes | None:
    if isinstance(text, bytes):
        data = text
    elif any(ord(c) > 0x7F for c in text):
        return None
    else:
        data = text.encode("ascii")
    # Python 3.11's strict base64 takes padding after a whole quantum, `TWFu==` and `TWFu====`.
    if fmt in ("base64", "base64url") and (len(data) % 4 or data.endswith(b"===")):
        return None
    try:
        if fmt == "base64":
            return binascii.a2b_base64(data, strict_mode=True)
        if fmt == "base64url":
            if b"+" in data or b"/" in data:
                return None
            return binascii.a2b_base64(
                data.translate(bytes.maketrans(b"-_", b"+/")), strict_mode=True
            )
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


# Cases


class Writer:
    """Collects the cases of the suite, each answer computed as the module's docstring says."""

    def __init__(self):
        self.families: list[lc.Family] = []
        self.counters: dict[str, int] = {}

    def family(self, name: str, about: str) -> list[dict]:
        cases: list[dict] = []
        self.families.append(lc.Family(name, about, cases))
        return cases

    def next_id(self, family: str, group: str) -> str:
        key = f"{family}.{group}"
        self.counters[key] = self.counters.get(key, 0) + 1
        return f"{key}.{self.counters[key]}"

    def read(
        self, cases: list[dict], family: str, group: str, fmt: str, text, options=None
    ) -> dict:
        """Adds the case of ``text``, or of octets that are no UTF-8 of one, given as ``bytes``."""
        if isinstance(text, bytes):
            units, whole = list(text), text
            characters = len(text.decode("utf-8", "replace"))
            size = len(text)
        else:
            units = lc.code_points(text)
            whole = "".join(map(chr, units))
            characters, size = len(units), utf8_size(units)
        if not builds(options or {}):
            raise SystemExit(f"{options}: a text read under options that make no parser")
        answer = scan(fmt, units, characters)
        verdict = independent(fmt, whole)
        octets = answer[1] if answer[0] == "accepted" else None
        if (verdict is None) != (octets is None) or (octets is not None and verdict != octets):
            raise SystemExit(
                f"{fmt} {text!r}: the scan answers {answer}, Python's codec {verdict!r}"
            )
        case = {"id": self.next_id(family, group), "format": fmt}
        if options:
            case["options"] = options
        if isinstance(text, bytes):
            case["octets"] = text.hex()
        else:
            case["input"] = lc.text(text)
        held = count(fmt, units, size)
        if octets is not None and held != len(octets):
            raise SystemExit(f"{fmt} {text!r}: {held} octets counted, and {len(octets)} read")
        broken = constraint(options or {}, held)
        if broken:
            case["refused"] = {"constraint": broken}
        elif octets is None:
            refused = {"reason": answer[1]}
            if answer[2] is not None:
                refused["index"] = answer[2]
            case["refused"] = refused
        else:
            case["accepted"] = octets.hex()
            case["written"] = encoded(fmt, octets)
        cases.append(case)
        return case


def utf8_size(units: list[int]) -> int:
    """The octets of the UTF-8 of code points, a lone surrogate three."""
    return sum(1 if c < 0x80 else 2 if c < 0x800 else 3 if c < 0x10000 else 4 for c in units)


def count(fmt: str, units: list[int], size: int) -> int:
    """The octets a text holds by its size alone, as the README says: the octets of its UTF-8, or
    those it is given as, less the ``=`` that end it."""
    pads = 0
    while pads < PADS[fmt] and pads < len(units) and units[-1 - pads] == ord("="):
        pads += 1
    return (size - pads) * BITS[fmt] // 8


def counted(fmt: str, text: str) -> int:
    units = lc.code_points(text)
    return count(fmt, units, utf8_size(units))


def greatest(options: dict) -> int:
    return options.get("max_length", options.get("length", DEFAULT))


def constraint(options: dict, held: int) -> str | None:
    if held < options.get("min_length", 0):
        return "min_length"
    if "max_length" in options and held > options["max_length"]:
        return "max_length"
    if "length" not in options and held > DEFAULT and "max_length" not in options:
        return "max_length"
    if "length" in options and held != options["length"]:
        return "length"
    return None


def builds(options: dict) -> bool:
    lo, hi, exact = options.get("min_length"), options.get("max_length"), options.get("length")
    if any(v is not None and not 0 <= v <= MOST for v in (lo, hi, exact)):
        return False
    if lo is not None and lo > greatest(options):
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
    length_limit(w)
    host_decoders(w)
    no_utf8(w)
    return w.families, []


def host_decoders(w: Writer) -> None:
    cases = w.family(
        "host-decoders",
        "Texts that a language's own decoder takes and RFC 4648 refuses: line feeds, carriage"
        " returns, spaces and tabs, alone and in runs that leave the length whole, and padding"
        " short of a quantum or past one.",
    )
    # A whole text, the same cut within its last quantum, and one with padding, cut within it.
    stems = {
        "base64": ("TWFu", ("TWF", "u"), ("TQ=", "=")),
        "base64url": ("TWFu", ("TWF", "u"), ("TQ=", "=")),
        "base32": ("MZXW6YTB", ("MZXW6YT", "B"), ("MY=====", "=")),
        "base16": ("4d", ("4", "d"), None),
    }
    for fmt, (stem, cut, padded) in stems.items():
        n = QUANTUM[fmt]
        for run in ("\n" * n, "\r" * n, "\r\n" * (n // 2), " " * n, "\t" * n):
            texts = [run, run + stem, cut[0] + run + cut[1], stem + run]
            if padded:
                texts += [padded[0] + run + padded[1], padded[0] + padded[1] + run]
            for text in texts:
                w.read(cases, "host-decoders", f"{fmt}.run", fmt, text)
        # One at either end, which a pattern or a trim may take. The length is not whole.
        for text in (stem + "\n", stem + "\r\n" * (2 if n == 2 else 1), "\n" + stem, stem + " "):
            if len(text) % n:
                w.read(cases, "host-decoders", f"{fmt}.one", fmt, text)
        # Two lines as MIME and PEM write them, each ended, whole in length with their line ends.
        for end in ("\r\n", "\n"):
            first = stem * (76 // len(stem))
            rest = stem * 2
            while len(first + end + rest + end) % n:
                rest += end[-1]
            w.read(cases, "host-decoders", f"{fmt}.lines", fmt, first + end + rest + end)
    for fmt, text in [("base64", "TWFuTWFu===="), ("base64", "TQ======"), ("base64", "TWE====="),
                      ("base64", "TWFu========"), ("base64url", "TWFuTWFu===="),
                      ("base64url", "TQ======"), ("base64url", "TWE====="),
                      ("base64url", "TWFu========"), ("base32", "AAAAAAA=A"),
                      ("base32", "AAAAAAA=AAAAAAAA"), ("base32", "77LQ======"),
                      ("base32", "MZXW6YTBAAAAAAA=A"), ("base32", "MY=============="),
                      ("base16", "0x4d"), ("base16", "4d:6"), ("base16", "+4")]:  # fmt: skip
        w.read(cases, "host-decoders", f"{fmt}.padding" if fmt != "base16" else fmt, fmt, text)


def no_utf8(w: Writer) -> None:
    family = "no-utf8"
    cases = w.family(
        family,
        "Octets that are no UTF-8 of a text, each refused: octets that continue no character, ones"
        " that begin one and are not continued, forms that UTF-8 does not have, a whole character"
        " beyond ASCII among them, and two faults or more at once, so that the order shows.",
    )
    e_acute, grinning = "\u00e9".encode(), "\U0001f600".encode()
    # An `=` and an `M` in two octets, a NUL in two and in three, an encoded surrogate of each half
    # and the two as a pair, a code point past the last, and octets that UTF-8 has nowhere.
    forms = [b"\xc0\xbd", b"\xc1\x8d", b"\xc0\x80", b"\xe0\x80\x80", b"\xed\xa0\x80",
             b"\xed\xb0\x80", b"\xed\xa0\xbd\xed\xb8\x80", b"\xf4\x90\x80\x80",
             b"\xf5\x80\x80\x80", b"\xfe", b"\xff"]  # fmt: skip
    # The order of judgement: the length, then in base32 the run of padding, then from the left.
    sixty_four = [b"T=\xbf$", b"T=\xbf$$", b"$=\xbf==", b"\xbfT===", b"=\xbf===", b"TQ=\xbf=",
                  b"TQ=\xff", b"TQ\xbf==", b"TQ\xff=", b"TWE\xbf=", b"TWE=\xbf", b"TWE=\xbf=",
                  b"TQ==\xbf", b"TQ==\xff", b"TQ==\xff\xff\xff\xff", b"TWE=\xbfTWFu",
                  b"TWFuT=\xbf==", b"TWFu$\xff==", b"TWFu\xff$=="]  # fmt: skip
    orders = {
        "base64": sixty_four,
        "base64url": sixty_four,
        "base32": [b"MY======\xbf", b"MY=====\xbf=", b"MY====\xbf==", b"MY\xbf======",
                   b"\xbfMY======", b"\xbfM=======", b"M\xff======", b"MZXW6Y==\xbf",
                   b"MZXW6Y\xbf==", b"\xff=======", b"\xff========", b"$\xbf=======",
                   b"$\xbf======", b"my\xbf======", b"MZXW6YT\xff=======\xbf=",
                   b"MZXW6YTB========\xbf", b"MZXW6YTB\xbf========"],
        "base16": [b"$\xbf", b"$\xbf4", b"4\xbf$", b"4\xbf=", b"=\xbf=", b"==\xbf", b"4d=\xbf=",
                   b"4d\xbf==", b"g\xff", b"\xffg", b"\xff\xff\xff", b"4d4\xbfg", b"4dg\xbf4",
                   b"04dbbf\xbf"],
    }  # fmt: skip
    for fmt in FORMATS:
        stem = {"base32": b"MZXW6YTB", "base16": b"4d"}.get(fmt, b"TWFu")
        n = QUANTUM[fmt]

        def add(group: str, text: bytes, options: dict | None = None, fmt: str = fmt) -> None:
            w.read(cases, family, f"{fmt}.{group}", fmt, text, options)

        # Alone. An octet that continues nothing is no character, and the text is not the empty one.
        for text in [b"\xbf", b"\x80", b"\xbf" * n, b"\xc3", b"\xc3" * n, b"\xff", b"\xff" * n]:
            add("alone", text)
        # One that continues nothing, added in each place, and put in place of each character.
        for at in range(n + 1):
            add("added", stem[:at] + b"\xbf" + stem[at:])
        for at in range(n):
            add("placed", stem[:at] + b"\x80" + stem[at + 1 :])
        # After whole quanta, and after a part of one.
        for text in [stem * 2, stem * 4]:
            add("after", text + b"\xbf")
        for text in [stem + b"\xbf" + stem, stem + b"\xbf" * n, stem + b"\xbf" * (n + 1)]:
            add("after", text)
        for part in range(1, n):
            add("after-part", stem + stem[:part] + b"\xbf")
            if part < n - 1:
                add("after-part", stem + stem[:part] + b"\xbf" * (n - part))
        # One that begins a character and is not continued, or not to its end.
        for lead in [b"\xc3", b"\xe2", b"\xf0", b"\xe2\x82", b"\xf0\x9f\x98"]:
            add("lead", stem[:-1] + lead)
            add("lead", stem + lead)
            add("lead", lead + stem[1:])
        for form in forms:
            add("form", stem[:-1] + form)
            add("form", stem + form)
            add("form", form + stem[1:])
        # A whole character beyond ASCII, refused at its first octet unless a fault is before it.
        for character in (e_acute, grinning):
            add("whole", stem[:1] + character + stem[2:] + b"\xbf")
            if n > 2:
                add("whole", stem[:-1] + character + b"\xbf")
            add("whole", b"\xbf" + character + stem[1:])
            add("whole", stem + character + b"\xbf")
            add("whole", b"\xff" + character + stem[2:])
        if fmt == "base32":
            # The run of padding is judged first, and its index counts the octets before it.
            add("whole", b"\xbf" + e_acute + b"AAAAA==")
            add("whole", grinning + b"\xbfAAAAA==")
        for text in orders[fmt]:
            add("order", text)
        # About the lengths from which a port may hand octets to its host's decoder.
        for quanta in (24 // n, 64 // n):
            before = stem * (quanta - 1)
            add("long", before + stem[:-1] + b"\xff")
            add("long", before + stem[:-1] + b"\xbf")
            add("long", before + b"\xbf" * n)
            add("long", before + stem + b"\xbf")
        add("long", stem * (16 // n) + b"\xbf" * 48)
        # The options judge the size, which is in octets, before the length, which is in characters.
        sized = [stem + b"\xbf", stem + b"\xbf" * n, stem[:-1] + b"\xbf", b"\xbf", b"\xff" * n]
        if fmt != "base16":
            padded = {"base32": b"MY======"}.get(fmt, b"TQ==")
            sized += [padded + b"\xbf", b"\xbf" + padded]
        for text in sized:
            held = count(fmt, list(text), len(text))
            add("sized", text, {"length": held})
            add("sized", text, {"length": held + 1})
            add("sized", text, {"min_length": held + 1})
            if held:
                add("sized", text, {"max_length": held - 1})
        if fmt in ("base64", "base64url"):
            # Of the 32 characters that a port may hand to its host's decoder.
            text = stem * 8 + b"\xbf"
            held = count(fmt, list(text), len(text))
            for opts in [{"max_length": 5}, {"min_length": held + 1}, {"length": held + 1}]:
                add("sized-long", text, opts)


def rfc_vectors(w: Writer) -> None:
    cases = w.family(
        "rfc-vectors",
        "RFC 4648 section 10's test vectors, read and written in each"
        " encoding, base64url taking base64's, base16 read in upper case as written there.",
    )
    vectors = {
        "base64": ["", "Zg==", "Zm8=", "Zm9v", "Zm9vYg==", "Zm9vYmE=", "Zm9vYmFy"],
        "base32": ["", "MY======", "MZXQ====", "MZXW6===", "MZXW6YQ=", "MZXW6YTB", "MZXW6YTBOI======"],
        "base16": ["", "66", "666F", "666F6F", "666F6F62", "666F6F6261", "666F6F626172"],
    }  # fmt: skip
    vectors["base64url"] = vectors["base64"]
    for fmt in FORMATS:
        for i, text in enumerate(vectors[fmt]):
            case = w.read(cases, "rfc-vectors", fmt, fmt, text)
            assert case["accepted"] == b"foobar"[:i].hex(), case


def alphabets(w: Writer) -> None:
    cases = w.family(
        "alphabets",
        "Every ASCII character in a quantum of each encoding: each of the"
        " alphabet read to its value, and each other refused where it stands.",
    )
    for fmt in FORMATS:
        q = QUANTUM[fmt]
        for c in ALPHABET[fmt]:
            w.read(cases, "alphabets", f"{fmt}.in", fmt, (c * q) if fmt != "base32" else c * 8)
        for code in range(0x80):
            c = chr(code)
            if c in ALPHABET[fmt] or c == "=":
                continue
            stem = {"base64": "TWFu", "base64url": "TWFu", "base32": "MZXW6YTB", "base16": "4d61"}[fmt]  # fmt: skip
            w.read(cases, "alphabets", f"{fmt}.out", fmt, stem[:1] + c + stem[2:])
        for i, c in enumerate(ALPHABET[fmt]):
            # A character of the alphabet as the last of a quantum, before the next.
            stem = {"base64": "TWF", "base64url": "TWF", "base32": "MZXW6YT", "base16": "4"}[fmt]
            if i % 4 == 0:
                w.read(cases, "alphabets", f"{fmt}.last", fmt, stem + c)


def lead_pairs() -> list[str]:
    """The first and the last character that each octet from C2 to F4 begins in UTF-8, by the Unicode
    Standard's Table 3-7: 102 characters, of 256 octets."""
    pairs = []
    for lead in range(0xC2, 0xF5):
        least = {0xE0: 0xA0, 0xF0: 0x90}.get(lead, 0x80)
        greatest = {0xED: 0x9F, 0xF4: 0x8F}.get(lead, 0xBF)
        after = (lead >= 0xE0) + (lead >= 0xF0)
        first = bytes([lead, least]) + b"\x80" * after
        last = bytes([lead, greatest]) + b"\xbf" * after
        pairs.append((first + last).decode())
    return pairs


def beyond_ascii(w: Writer) -> None:
    cases = w.family(
        "beyond-ascii",
        "Characters beyond ASCII, each in each place of a quantum,"
        " refused at the character, the length counted in code points.",
    )
    stems = {"base64": "TWFu", "base64url": "TWFu", "base32": "MZXW6YTB", "base16": "4d61"}
    for fmt in FORMATS:
        stem = stems[fmt]
        for c in BEYOND_ASCII:
            for at in range(len(stem)):
                w.read(cases, "beyond-ascii", fmt, fmt, stem[:at] + chr(c) + stem[at + 1 :])
            # The character added rather than put in place: refused for its length in code points.
            w.read(cases, "beyond-ascii", f"{fmt}.added", fmt, stem + chr(c))
    # About 24, from which a port may hand a text to its host's decoder: whole in UTF-16 units and
    # not in code points, the other way, and each side of it.
    wide = "\U0001f600"
    for fmt in ("base64", "base64url"):
        for text in ["A" * 22 + wide, "A" * 20 + wide * 2, "A" * 24 + wide, "A" * 16 + wide * 4,
                     "A" * 19 + wide, "A" * 20 + wide * 4, "A" * 23 + wide, "A" * 21 + wide + "=="]:  # fmt: skip
            w.read(cases, "beyond-ascii", f"{fmt}.long", fmt, text)
    # Before a refusal's index, which base32 alone can give, its padding being judged first.
    for text in ["\U0001f600AAAAA==", "\U0001f600\U0010ffffAAAA==", "\u00e9AAAAA==", "\U0001f600AA=====",
                 "\U0001f600=======", "AAAAAAAA\U0001f600AAAAA==", "\ud800AAAAA==", "\udc00\udc00AA===="]:  # fmt: skip
        w.read(cases, "beyond-ascii", "base32.padding", "base32", text)
    # A character of each octet that begins one, as many as make a whole number of quanta: a count
    # that is wrong of one of them is of no right length.
    firsts, lasts = ("".join(pair[at] for pair in lead_pairs()) for at in (0, 1))
    for fmt in FORMATS:
        for text in (firsts, lasts):
            fill = "A" * (-len(text) % QUANTUM[fmt])
            w.read(cases, "beyond-ascii", f"{fmt}.lead", fmt, text + fill)


def lengths(w: Writer) -> None:
    cases = w.family(
        "lengths",
        "Texts of every length to three quanta and one more, judged for"
        " their length before any character.",
    )
    fill = {"base64": "TWFuTWFuTWFuTWFu", "base64url": "TWFuTWFuTWFuTWFu",
            "base32": "MZXW6YTBMZXW6YTBMZXW6YTBMZXW6YTB", "base16": "4d614d61"}  # fmt: skip
    for fmt in FORMATS:
        for n in range(3 * QUANTUM[fmt] + 2):
            w.read(cases, "lengths", fmt, fmt, fill[fmt][:n])
        # A character outside the alphabet in a text of the wrong length: the length is judged first.
        w.read(cases, "lengths", f"{fmt}.first", fmt, "$" * (QUANTUM[fmt] + 1))
        w.read(cases, "lengths", f"{fmt}.space", fmt, fill[fmt][: QUANTUM[fmt]] + " ")


def padding(w: Writer) -> None:
    cases = w.family(
        "padding",
        "The pad character in every place of a final quantum and of one"
        " before it, alone and in runs, in base64, base64url and base32.",
    )
    for fmt in ("base64", "base64url"):
        data = "TWFu"
        for at in range(4):
            for run in range(1, 5 - at):
                quantum = data[:at] + "=" * run + data[at + run :]
                w.read(cases, "padding", f"{fmt}.last", fmt, quantum)
                w.read(cases, "padding", f"{fmt}.second-last", fmt, quantum + "TWFu")
                w.read(cases, "padding", f"{fmt}.after", fmt, "TWFu" + quantum)
        for text in ["TQ==", "TWE=", "TQ==TQ==", "TWE=TWE=", "TQ===", "TQ=====", "TWE====A", "TQ==A===",
                     "TWE=A===", "TQ=A", "TQ=" + "A", "TWE=", "====", "========", "TW==TWFu", "TWE=TWFu"]:  # fmt: skip
            w.read(cases, "padding", f"{fmt}.runs", fmt, text)
    for pads in range(9):
        data = "MZXW6YTB"[: 8 - pads] + "=" * pads
        w.read(cases, "padding", "base32.run", "base32", data)
        w.read(cases, "padding", "base32.run-after", "base32", "MZXW6YTB" + data)
        w.read(cases, "padding", "base32.run-before", "base32", data + "MZXW6YTB")
    for text in ["MZ=W6YTB", "M=XW6YTB", "MZXW6YT=", "MZXW6Y=B", "MY======MZXW6YTB", "MY=====A",
                 "MZXW6YTB========", "MZXW6YTBMY======", "========MZXW6YTB", "M=======", "MZXQ====",
                 "MZXW6===", "MZXW6YQ=", "MZXW====", "MZX=====", "MZXW6Y==", "MZXW6YT="]:  # fmt: skip
        w.read(cases, "padding", "base32.runs", "base32", text)
    for text in ["4d==", "4d61====", "=4", "4=", "=="]:
        w.read(cases, "padding", "base16", "base16", text)
    # A run of more than 4,096, which a port that looks at a part of a text at a time goes past.
    for fmt, data in [("base64", "TWFu"), ("base32", "MZXW6YTB")]:
        for text in ["=" * 4104, data + "=" * 4104]:
            w.read(cases, "padding", f"{fmt}.long", fmt, text)


def first_fault(w: Writer) -> None:
    cases = w.family(
        "first-fault",
        "Texts holding two faults, refused for the one the README judges"
        " first: the length, then in base32 the run of padding, then from the left.",
    )
    texts = {
        "base64": ["$WF=", "TW=$", "T=$$", "$===", "TWE=$$$$", "TQ==$$$$", "TQ=$TWFu", "TW$=TQ==",
                   "TWFu$WF=", "-_+/", "+/-_", "TWFu=$$$"],
        "base64url": ["$WF=", "TW=$", "+/-_", "-_+/", "TQ==+/+/", "T===+/+/"],
        "base32": ["$=======", "my======", "$Y======", "MZ$=====", "M$======", "$$$$$$$=",
                   "MZXW6Y$=", "MZXW6Y==", "my====== ", "MZXW6YTB========"],
        "base16": ["zz", "az", "za", "z", "zzz", "0g0g", "g000"],
    }  # fmt: skip
    for fmt, items in texts.items():
        for text in items:
            w.read(cases, "first-fault", fmt, fmt, text)


def octets(w: Writer) -> None:
    cases = w.family(
        "octets",
        "Octets of every value and of each length to twenty, written and"
        " read back, the text written by Python's encoders.",
    )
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
    cases = w.family(
        "choice-trailing-bits",
        "Final characters whose bits beyond the last octet are"
        " not zero, accepted and written back with them zero, a choice RFC 4648 section"
        " 3.5 leaves to a decoder.",
    )
    for fmt in ("base64", "base64url"):
        for last in ALPHABET[fmt][:16]:
            w.read(cases, "choice-trailing-bits", f"{fmt}.one", fmt, "T" + last + "==")
        for last in ALPHABET[fmt][:8]:
            w.read(cases, "choice-trailing-bits", f"{fmt}.two", fmt, "TW" + last + "=")
        w.read(cases, "choice-trailing-bits", f"{fmt}.long", fmt, "TWFuTWFuTWFuTWFuTWFuTWFuTWF/")
        w.read(cases, "choice-trailing-bits", f"{fmt}.long", fmt, "TWFuTWFuTWFuTWFuTWFuTWFuT/==")
    for text in ["MZ======", "MZ7=====", "MZXR====", "MZXQ7===", "MZXW7===", "MZXW6YR=", "MZXW6Y7=",
                 "M7======", "77======", "7777777="]:  # fmt: skip
        w.read(cases, "choice-trailing-bits", "base32", "base32", text)


def options(w: Writer) -> None:
    cases = w.family(
        "options",
        "The options length, min_length and max_length, at each bound and"
        " either side, together, and before the form of the text.",
    )
    texts = {"base64": ["", "TQ==", "TWE=", "TWFu", "TWFuTQ==", "TWFuTWFuTWFu"],
             "base64url": ["", "TQ==", "TWFu"], "base32": ["", "MY======", "MZXW6YTB"],
             "base16": ["", "4d", "4d61", "4d616e"]}  # fmt: skip
    for fmt, items in texts.items():
        for text in items:
            for opts in [{"length": 0}, {"length": 1}, {"length": 3}, {"min_length": 1}, {"min_length": 2},
                         {"max_length": 0}, {"max_length": 2}, {"min_length": 1, "max_length": 3},
                         {"min_length": 0, "max_length": MOST}, {"length": MOST}]:  # fmt: skip
                w.read(cases, "options", fmt, fmt, text, opts)
    for fmt, text in [("base64", "TW$="), ("base64", "TWE"), ("base32", "MZXW6Y=="), ("base16", "4z"),
                      ("base64url", "+/==")]:  # fmt: skip
        # The group syntax-first stood here, and its name is not given again.
        for opts in [{"length": 9}, {"min_length": 9}, {"max_length": 0}]:
            w.read(cases, "options", f"{fmt}.length-first", fmt, text, opts)
        held = counted(fmt, text)
        for opts in [{"length": held}, {"min_length": held}, {"max_length": held}]:
            w.read(cases, "options", f"{fmt}.form-next", fmt, text, opts)
    # Two options broken at once: min_length is judged first, then max_length, then length.
    for fmt, text, opts in [("base16", "4d", {"min_length": 2, "length": 2}),
                            ("base16", "4d616e", {"max_length": 2, "length": 2}),
                            ("base16", "", {"min_length": 1, "max_length": 3, "length": 2}),
                            ("base16", "4d616e6e", {"min_length": 1, "max_length": 3, "length": 2})]:  # fmt: skip
        w.read(cases, "options", "base16.order", fmt, text, opts)
    for fmt in FORMATS:
        for opts in [{"length": -1}, {"min_length": -1}, {"max_length": -1}, {"min_length": 3, "max_length": 2},
                     {"min_length": 3, "length": 2}, {"max_length": 3, "length": 4},
                     {"min_length": 2, "max_length": 2, "length": 3},
                     {"min_length": 1, "length": 0}]:  # fmt: skip
            assert not builds(opts)
            cases.append(
                {
                    "id": w.next_id("options", f"{fmt}.refused"),
                    "format": fmt,
                    "options": opts,
                    "refused": {"options": True},
                }
            )


def test_tables(w: Writer) -> None:
    cases = w.family(
        "module-tables",
        "Refusals and reads first stated as one port's test tables, of which no port is the"
        " reference, each answered here by Python's codecs and the README's rules.",
    )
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
             ("base16", "ab=="), ("base16", "ab cd"), ("base16", "ab c"), ("base16", "\uff10\uff11"),
             ("base16", "deadbeef"), ("base32", "32W353Y="), ("base64", "3q2+7w=="), ("base64url", "3q2-7w=="),
             ("base64", "TWF="), ("base64", "TR=="), ("base32", "MZ======")]  # fmt: skip
    for fmt, text in table:
        w.read(cases, "module-tables", fmt, fmt, text)


def sampled(w: Writer) -> None:
    cases = w.family(
        "sampled",
        "Texts drawn at random from each alphabet, the pad character and a"
        " few others, of lengths to 64, seeded so that every run draws the same.",
    )
    rng = random.Random(1948)
    for fmt in FORMATS:
        others = "= $-_+/\n" + ("abc" if fmt == "base32" else "") + "é"
        for _ in range(150):
            n = rng.choice([QUANTUM[fmt] * rng.randrange(1, 17), rng.randrange(0, 65)])
            chars = [
                rng.choice(ALPHABET[fmt]) if rng.random() < 0.93 else rng.choice(others)
                for _ in range(n)
            ]
            if rng.random() < 0.4 and fmt != "base16" and n >= 2:
                k = rng.choice([1, 2] if fmt != "base32" else [1, 3, 4, 6])
                chars[-k:] = ["="] * min(k, n)
            w.read(cases, "sampled", fmt, fmt, "".join(chars))


def length_limit(w: Writer) -> None:
    family = "choice-length-limit"
    cases = w.family(
        family,
        "Numbers of octets at a limit and either side, counted by the text's size before it is read,"
        " in ASCII and beyond it and where the text is malformed as well; and the options that"
        " admit nothing, by which the default and the upper bound are told.",
    )
    wide = ("\u00e9", "\u20ac", "\U0001f600", "\ud800", "\udc00")
    for fmt in FORMATS:

        def add(group: str, text: str, options: dict, fmt: str = fmt) -> None:
            w.read(cases, family, f"{fmt}.{group}", fmt, text, options)

        # The fewest octets of a text that count as 5, 6 and 7, and the most.
        for held in (5, 6, 7):
            fewest = -(-held * 8 // BITS[fmt])
            most = ((held + 1) * 8 - 1) // BITS[fmt]
            for size in sorted({fewest, most}):
                for character in wide:
                    bytes_of = len(character.encode("utf-8", "surrogatepass"))
                    text = "A" * (size - 2 * bytes_of) + character * 2
                    add("beyond-ascii", text, {"min_length": 6, "max_length": 6})
                    if size == fewest:
                        add("beyond-ascii", text, {"length": 6})
            for text in ["A" * fewest, "$" * most]:
                add("malformed", text, {"min_length": 6, "max_length": 6})
        # An `=` that ends the text is not counted, up to as many as the encoding has.
        for text in ["=", "==", "====", "========", "TQ===", "AAAAAAAA========"]:
            for held in (counted(fmt, text),):
                add("padding", text, {"max_length": held})
                add("padding", text, {"length": held + 1})
                if held:
                    add("padding", text, {"max_length": held - 1})
        text = encoded(fmt, b"M")
        # A length is a choice by itself: it stands in place of the default of max_length.
        for opts in [{"min_length": DEFAULT}, {"max_length": DEFAULT + 1}, {"max_length": MOST},
                     {"min_length": MOST, "max_length": MOST}, {"length": DEFAULT}, {"length": DEFAULT + 1},
                     {"length": MOST}, {"length": MOST, "max_length": MOST},
                     {"min_length": DEFAULT + 1, "length": DEFAULT + 1}]:  # fmt: skip
            add("bounds", text, opts)
        for opts in [{"min_length": DEFAULT + 1}, {"max_length": MOST + 1}, {"length": MOST + 1},
                     {"min_length": MOST + 1, "max_length": MOST + 1},
                     {"length": DEFAULT + 1, "max_length": DEFAULT}, {"min_length": 2, "length": 1},
                     {"max_length": lc.LARGEST}, {"length": lc.LARGEST}]:  # fmt: skip
            if builds(opts):
                raise SystemExit(f"{opts}: options that make a parser")
            case = {"id": w.next_id(family, f"{fmt}.refused"), "format": fmt, "options": opts}
            cases.append({**case, "refused": {"options": True}})
        # The size of each octet that begins a character, with those that follow it: one octet more,
        # or one less, in one text or the other, is another number.
        every = "".join(lead_pairs())
        for text in ("A" + every, "A" * 2 + every, "A" * 3 + every, "A" * 4 + every):
            add("lead", text, {"length": counted(fmt, text)})
        if fmt not in ("base64", "base64url"):
            continue
        # Texts that a port may hand to its host's decoder, being of whole quanta and 24 characters
        # or more. The options are judged before it sees one, so no refusal for them is the decoder's.
        foreign = {"base64": "-", "base64url": "+"}[fmt]
        for text in ["TWFu" * 6, "TWFu" * 8, "TWFu" * 7 + "TQ==", "TWFu" * 7 + "TWF!", "TWFu" * 7 + "TWF" + foreign,
                     "TQ==" + "TWFu" * 7, "TWFu" * 7 + "TWF\u00e9"]:  # fmt: skip
            held = counted(fmt, text)
            for opts in [{"max_length": 5}, {"max_length": held - 1}, {"min_length": held + 1},
                         {"length": held - 1}, {"length": held + 1}, {"length": held}]:  # fmt: skip
                add("long", text, opts)


if __name__ == "__main__":
    lc.main_write(HERE, families)
