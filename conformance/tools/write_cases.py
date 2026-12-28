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

A ``value`` case states a write of octets under its options, by the rule of a write: the text is
Python's encoders', read back by the scan and by the codecs to the same octets, and the octets are
judged by the options as a read of that text is, their number being the octets themselves. No value
of octets has a writer's reason: every one has a text in each encoding.

``--check`` writes nothing, and exits 1 if a file differs from what this script would write.
"""

from __future__ import annotations

import base64
import binascii
import itertools
import random
import re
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
PAD = ord("=")
# The option of ltr8-io/ltr8-bytes#55, proposed and not ruled, and the formats that take it.
OPTION = "allow_missing_padding"
UNPADDED = ("base64", "base64url")
# The lengths about which a port hands base64 to its host's decoder: the Java's, 24 characters of a
# text and 64 octets (ltr8-io/ltr8-bytes#54). No other port has one that a case can reach.
THRESHOLDS = (24, 64)

# Characters beyond ASCII the suite reads in a text, each a kind a scanner could mistake: a Latin-1
# letter, a control, a separator, a byte order mark, a fullwidth digit and letter, the replacement
# character, and two beyond the Basic Multilingual Plane.
BEYOND_ASCII = [0x80, 0xA0, 0xE9, 0x100, 0x2028, 0x3000, 0xFEFF, 0xFF10, 0xFF21, 0xFFFD, 0x1D400,
                0x1F600]  # fmt: skip


# The rules the README states, as a scan.


def scan(fmt: str, units: list[int], characters: int, allow: bool = False):
    """The answer the README's rules give a text of ``units``: ``("accepted", octets)`` or
    ``("refused", reason, index)``, the index None where the reason names none. ``units`` are the
    text's code points, or its octets where those are no UTF-8, and ``characters`` is its length,
    each well-formed character and each maximal subpart of an ill-formed sequence one. ``allow``
    reads base64 or base64url under ``allow_missing_padding``: a text of 4n + 1 characters that
    does not end in ``=`` is refused for its length, and the quantum a text ends within is whole."""
    if allow:
        if characters % 4 == 1 and units[-1] != PAD:
            return ("refused", "LENGTH", None)
        return scan_base64(fmt, units, allow=True)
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


def scan_base64(fmt: str, units: list[int], allow: bool = False):
    """From the left. Under ``allow`` a single ``=`` after two characters may end the text, and a
    text may end within a quantum; one that ends after a single character of one is refused for
    its length, which the length judged first has done wherever it does not end in ``=``."""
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
        if c != PAD:
            return ("refused", "CHARACTER", i)
        if held == 3:
            end = i + 1
            out += bytes([bits >> 10 & 0xFF, bits >> 2 & 0xFF])
        elif held == 2 and units[i + 1 : i + 2] == [PAD]:
            end = i + 2
            out += bytes([bits >> 4 & 0xFF])
        elif held == 2 and allow and i + 1 == len(units):
            end = i + 1
            out += bytes([bits >> 4 & 0xFF])
        else:
            return ("refused", "PADDING", i)
        return ("accepted", bytes(out)) if end == len(units) else ("refused", "TRAILING", end)
    if held and not allow:
        raise SystemExit(f"{fmt}: a text the strict scan was given of no whole number of quanta")
    if held == 1:
        return ("refused", "LENGTH", None)
    if held == 3:
        out += bytes([bits >> 10 & 0xFF, bits >> 2 & 0xFF])
    elif held == 2:
        out += bytes([bits >> 4 & 0xFF])
    return ("accepted", bytes(out))


def scan_length_last(fmt: str, units: list[int], characters: int):
    """The other order #55 could have ruled: from the left first, and the length only where the
    scan ends after a single character of a quantum."""
    del characters
    return scan_base64(fmt, units, allow=True)


def scan_length_before_run(fmt: str, units: list[int], characters: int):
    """The other reading of #55's fourth point: the length judged first is that of the characters
    before the run of ``=`` that ends the text, so that ``TWFuT=`` is refused for its length."""
    run = 0
    while run < len(units) and units[-1 - run] == PAD:
        run += 1
    if (characters - run) % 4 == 1:
        return ("refused", "LENGTH", None)
    return scan(fmt, units, characters, allow=True)


def scan_length_whole(fmt: str, units: list[int], characters: int):
    """A third reading of #55's fourth point, RFC 7515 appendix C's: every text of 4n + 1
    characters is refused for its length, judged first and by itself, ``TQ===`` among them."""
    if characters % 4 == 1:
        return ("refused", "LENGTH", None)
    return scan(fmt, units, characters, allow=True)


# Each alphabet's two characters that the other has in their place.
OTHER = {"base64": {ord("-"): ord("+"), ord("_"): ord("/")},
         "base64url": {ord("+"): ord("-"), ord("/"): ord("_")}}  # fmt: skip


def scan_other_alphabet(fmt: str, units: list[int], characters: int):
    """The other reading of the alphabets under #55's option: the other alphabet's two characters
    read as this one's."""
    return scan(fmt, [OTHER[fmt].get(c, c) for c in units], characters, allow=True)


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


def independent_unpadded(fmt: str, text: str | bytes, characters: int) -> bytes | None:
    """The verdict and the octets under ``allow_missing_padding`` as RFC 7515 appendix C reads a
    text: ``=`` added at its end to make a whole number of quanta, and the text read by Python's
    codecs. One of 4n + 1 characters that does not end in ``=`` is malformed there."""
    pad = "=" if isinstance(text, str) else b"="
    if characters % 4 == 1 and not text.endswith(pad):
        return None
    return independent(fmt, text + pad * (-characters % 4))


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
        else:
            units = lc.code_points(text)
            whole = "".join(map(chr, units))
            characters = len(units)
        if not builds(options or {}):
            raise SystemExit(f"{options}: a text read under options that make no parser")
        allow = (options or {}).get(OPTION, False)
        if allow and fmt not in UNPADDED:
            raise SystemExit(f"{fmt}: {OPTION} set is an option of base64 and base64url alone")
        answer = scan(fmt, units, characters, allow)
        if allow:
            verdict = independent_unpadded(fmt, whole, characters)
            # The reason and the index again, of the text that `=` added at its end makes whole.
            pads = -characters % 4
            again = scan(fmt, units + [PAD] * pads, characters + pads)
            if answer[1] != "LENGTH" and answer != again:
                raise SystemExit(f"{fmt} {text!r}: the scan answers {answer}, padded {again}")
        else:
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
        held = count(fmt, units, characters)
        if octets is not None and held != len(octets):
            raise SystemExit(f"{fmt} {text!r}: {held} octets counted, and {len(octets)} read")
        broken = constraint(options or {}, held)
        if broken:
            case["refused"] = {"constraint": broken, "count": held}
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

    def value(
        self, cases: list[dict], family: str, group: str, fmt: str, data: bytes, options=None
    ) -> dict:
        """Adds the case of a write of the octets ``data`` under ``options``."""
        options = options or {}
        if not builds(options) or (options.get(OPTION) and fmt not in UNPADDED):
            raise SystemExit(f"{fmt} {options}: a value written under options that make no parser")
        case = {"id": self.next_id(family, group), "format": fmt}
        if options:
            case["options"] = options
        case["value"] = data.hex()
        answer = write_under(fmt, data, options)
        if answer[0] == "written":
            case["written"] = answer[1]
        else:
            case["refused"] = {"constraint": answer[1], "count": answer[2]}
        cases.append(case)
        return case


def write_under(fmt: str, data: bytes, options: dict) -> tuple:
    """What a format made with ``options`` writes for the octets ``data``, by the rule of a write:
    ``("written", text)``, or ``("constraint", name, count)`` where the read of the text it would
    write is refused for an option of length, the count being the octets. The text is Python's
    encoders', padded under ``allow_missing_padding`` too, and reads back as ``data`` by the scan
    under the options and by Python's codecs."""
    text = encoded(fmt, data)
    units = lc.code_points(text)
    allow = options.get(OPTION, False)
    if scan(fmt, units, len(units), allow) != ("accepted", data) or independent(fmt, text) != data:
        raise SystemExit(f"{fmt} {data.hex()}: written {text!r}, which reads back otherwise")
    held = count(fmt, units, len(units))
    if held != len(data):
        raise SystemExit(f"{fmt} {data.hex()}: written {text!r}, whose size holds {held} octets")
    broken = constraint(options, held)
    return ("constraint", broken, held) if broken else ("written", text)


def count(fmt: str, units: list[int], size: int) -> int:
    """The octets a text holds by its size alone, as the README says: its characters, code points
    or the maximal subparts of octets that are no UTF-8, less the ``=`` that end it."""
    pads = 0
    while pads < PADS[fmt] and pads < len(units) and units[-1 - pads] == ord("="):
        pads += 1
    return (size - pads) * BITS[fmt] // 8


def counted(fmt: str, text: str) -> int:
    units = lc.code_points(text)
    return count(fmt, units, len(units))


def greatest(options: dict) -> int:
    """The maximum: the ``max_length`` set, else the most any option admits where ``length`` is
    set, else the default (ltr8-io/ltr8-bytes#58)."""
    if "max_length" in options:
        return options["max_length"]
    return MOST if "length" in options else DEFAULT


def constraint(options: dict, held: int) -> str | None:
    if held < options.get("min_length", 0):
        return "min_length"
    if held > greatest(options):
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
    long_texts(w)
    missing_padding(w)
    writing(w)
    hold_rewrites([c for f in w.families for c in f.cases])
    return w.families, []


def hold_rewrites(cases: list[dict]) -> None:
    """The contract's write again of a value read and refused for a constraint on it: each case
    refused for an option of length whose text, read with the options of length left out, gives a
    value, has that value written again under all its options refused for the same option, with
    the case's count. The options count the value's octets, so it is so of every such case, and no
    default length is met by a value that the suite holds; a case that would be otherwise stops the
    writer, and would be stated as a ``value`` case of its own."""
    for case in cases:
        refused = case.get("refused", {})
        if refused.get("constraint") not in LENGTHS or "value" in case:
            continue
        units, characters = subject(case)
        options = case.get("options", {})
        answer = scan(case["format"], units, characters, options.get(OPTION, False))
        if answer[0] != "accepted":
            continue
        again = write_under(case["format"], answer[1], options)
        if again != ("constraint", refused["constraint"], refused["count"]):
            raise SystemExit(f"{case['id']}: refused for {refused}, and written again {again}")
        if len(answer[1]) >= DEFAULT:
            raise SystemExit(f"{case['id']}: a value of {len(answer[1])} octets, past a default")


# The writes of octets: ``value`` cases, each answered by ``write_under``.

# RFC 4648 section 10's octets, and a value of each length the Java hands to its host's encoder
# about: fewer than 24 octets of base64 are written into an array by the library, and more by the
# JDK (ltr8-io/ltr8-bytes#54).
FOOBAR = [b"foobar"[:n] for n in range(7)]
ABOUT_HOST = (23, 24, 25)


def writing(w: Writer) -> None:
    family = "writing"
    cases = w.family(
        family,
        "Octets written by each format: RFC 4648 section 10's octets and octets about the lengths a"
        " port hands to its host's encoder, under no option, and under the options of length at"
        " each bound and either side, together and in their order, refused with the number of"
        " octets as the count.",
    )
    rng = random.Random(9562)
    for fmt in FORMATS:

        def add(group: str, data: bytes, options: dict | None = None, fmt: str = fmt) -> None:
            w.value(cases, family, f"{fmt}.{group}", fmt, data, options)

        for data in FOOBAR:
            add("plain", data)
        add("plain", bytes(range(256)))
        for n in ABOUT_HOST:
            add("plain", bytes(rng.randrange(256) for _ in range(n)))
        # Each option at the number of octets, one below and one above: the text's characters are
        # more than its octets, so a write that counts them refuses where the octets are admitted.
        for data in FOOBAR:
            n = len(data)
            sizes = [{"min_length": n}, {"min_length": n + 1}, {"max_length": n},
                     {"max_length": n + 1}, {"length": n}, {"length": n + 1},
                     {"min_length": n, "max_length": n}]  # fmt: skip
            if n:
                sizes += [{"min_length": n - 1}, {"max_length": n - 1}, {"length": n - 1}]
            for opts in sizes:
                add("bounds", data, opts)
        # Two options or three broken at once: min_length is judged first, then max_length, then
        # length.
        for data, opts in [(b"foo", {"min_length": 4, "length": 4}),
                           (b"foo", {"max_length": 2, "length": 2}),
                           (b"foo", {"min_length": 4, "max_length": 5, "length": 4}),
                           (b"", {"min_length": 1, "max_length": 3, "length": 2}),
                           (b"foobar", {"min_length": 1, "max_length": 3, "length": 2}),
                           (b"foobar", {"min_length": 7, "max_length": 7}),
                           (b"fo", {"min_length": 0, "max_length": 3, "length": 3})]:  # fmt: skip
            add("order", data, opts)
        # A bound of none: the empty value alone is written.
        for data in (b"", b"f"):
            for opts in [{"max_length": 0}, {"length": 0}, {"min_length": 0}]:
                add("zero", data, opts)
        # Of the lengths a port may hand to its host's encoder.
        for n in ABOUT_HOST:
            data = bytes(rng.randrange(256) for _ in range(n))
            for opts in [{"max_length": n}, {"max_length": n - 1}, {"min_length": n + 1},
                         {"length": n}, {"length": n + 1}]:  # fmt: skip
                add("long", data, opts)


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
        " beyond ASCII among them, and two faults or more at once, so that the order shows; and"
        " sizes the options refuse, counted in characters as UTF-8 decodes them.",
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
        # The options judge the size before the length, each in characters.
        sized = [stem + b"\xbf", stem + b"\xbf" * n, stem[:-1] + b"\xbf", b"\xbf", b"\xff" * n]
        if fmt != "base16":
            padded = {"base32": b"MY======"}.get(fmt, b"TQ==")
            sized += [padded + b"\xbf", b"\xbf" + padded]
        for text in sized:
            held = count(fmt, list(text), len(text.decode("utf-8", "replace")))
            add("sized", text, {"length": held})
            add("sized", text, {"length": held + 1})
            add("sized", text, {"min_length": held + 1})
            if held:
                add("sized", text, {"max_length": held - 1})
        if fmt in ("base64", "base64url"):
            # Of the 32 characters that a port may hand to its host's decoder.
            text = stem * 8 + b"\xbf"
            held = count(fmt, list(text), len(text.decode("utf-8", "replace")))
            for opts in [{"max_length": 5}, {"min_length": held + 1}, {"length": held + 1}]:
                add("sized-long", text, opts)
    # After every format's cases, so that each case before them keeps its place in the file.
    for fmt in FORMATS:
        stem = {"base32": b"MZXW6YTB", "base16": b"4d"}.get(fmt, b"TWFu")

        def add(group: str, text: bytes, options: dict | None = None, fmt: str = fmt) -> None:
            w.read(cases, family, f"{fmt}.{group}", fmt, text, options)

        # The options count each maximal subpart of an ill-formed sequence as one character
        # (Unicode section 3.9), so a subpart of more than one octet gives one number of octets by
        # its size and its octets another, and two octets that are two subparts give one more than
        # they would as one. Each follows a run of the alphabet as long as makes one character fewer
        # give another number, and one as long as makes its octets give another, where it has more
        # octets than characters and those are two runs. A whole character beyond ASCII is a text,
        # and choice-length-limit counts it.
        for part in [b"\xe2\x82", b"\xf0\x9f\x98", b"\xf4\x8f\xbf", b"\xe0\x80", b"\xed\xa0",
                     b"\xf4\x90"]:  # fmt: skip
            characters = len(part.decode("utf-8", "replace"))
            octets = len(part)

            def by_size(n: int, fmt: str = fmt) -> int:
                return n * BITS[fmt] // 8

            runs = []
            for more in (-1, octets - characters) if octets > characters else (-1,):
                run = next(
                    k
                    for k in range(1, 9)
                    if by_size(k + characters) != by_size(k + characters + more)
                )
                runs += [run] if run not in runs else []
            for run in runs:
                text = (stem * 2)[:run] + part
                held = count(fmt, list(text), len(text.decode("utf-8", "replace")))
                for opts in [{"length": held}, {"length": held + 1}, {"min_length": held + 1}]:
                    add("counted", text, opts)
                add("counted", text, {"max_length": held - 1})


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
        "Numbers of octets at a limit and either side, counted by the text's size in code points"
        " before it is read, in ASCII and beyond it and where the text is malformed as well; the"
        " options that admit nothing, by which the default and the upper bound are told, and writes"
        " under those that admit; and a text whose code points, octets of UTF-8, UTF-16 units and"
        " octets counted all differ, refused with the octets as its count.",
    )
    wide = ("\u00e9", "\u20ac", "\U0001f600", "\ud800", "\udc00")
    for fmt in FORMATS:

        def add(group: str, text: str, options: dict, fmt: str = fmt) -> None:
            w.read(cases, family, f"{fmt}.{group}", fmt, text, options)

        # The fewest code points that count as 5, 6 and 7, and the most, two of them wide: a port
        # that counts octets, or UTF-16 units, counts another number.
        for held in (5, 6, 7):
            fewest = -(-held * 8 // BITS[fmt])
            most = ((held + 1) * 8 - 1) // BITS[fmt]
            for size in sorted({fewest, most}):
                for character in wide:
                    text = "A" * (size - 2) + character * 2
                    add("beyond-ascii", text, {"min_length": 6, "max_length": 6})
                    if size == fewest:
                        add("beyond-ascii", text, {"length": 6})
            for text in ["A" * fewest, "$" * most]:
                add("malformed", text, {"min_length": 6, "max_length": 6})
        # An `=` that ends the text is not counted, up to as many as the encoding has.
        # The last ends in six `=` and is of no whole number of quanta: base32 leaves all six out,
        # and a count that left out five would count one octet more.
        for text in ["=", "==", "====", "========", "TQ===", "AAAAAAAA========", "AAA======"]:
            for held in (counted(fmt, text),):
                add("padding", text, {"max_length": held})
                add("padding", text, {"length": held + 1})
                if held:
                    add("padding", text, {"max_length": held - 1})
        text = encoded(fmt, b"M")
        # A length is a choice by itself: beside it the maximum is 128 MiB, and not the default.
        for opts in [{"min_length": DEFAULT}, {"max_length": DEFAULT + 1}, {"max_length": MOST},
                     {"min_length": MOST, "max_length": MOST}, {"length": DEFAULT}, {"length": DEFAULT + 1},
                     {"length": MOST}, {"length": MOST, "max_length": MOST},
                     {"min_length": DEFAULT + 1, "length": DEFAULT + 1}]:  # fmt: skip
            add("bounds", text, opts)
        for opts in [{"min_length": DEFAULT + 1}, {"max_length": MOST + 1}, {"length": MOST + 1},
                     {"min_length": MOST + 1, "max_length": MOST + 1},
                     {"length": DEFAULT + 1, "max_length": DEFAULT}, {"min_length": 2, "length": 1},
                     {"max_length": lc.LARGEST}, {"length": lc.LARGEST},
                     # A `min_length` alone, above the default maximum: at 128 MiB, the most an
                     # option admits, and either side.
                     {"min_length": MOST - 1}, {"min_length": MOST}, {"min_length": MOST + 1}]:  # fmt: skip
            if builds(opts):
                raise SystemExit(f"{opts}: options that make a parser")
            case = {"id": w.next_id(family, f"{fmt}.refused"), "format": fmt, "options": opts}
            cases.append({**case, "refused": {"options": True}})
        # A character of each octet that begins one in UTF-8, of two, three and four octets, each
        # counted one: a port that counts octets, or one an octet that begins a character, counts
        # another number.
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
    # The bounds again, of a write: the octets of each text of `bounds` written under the same
    # options, the number judged being the octets.
    for fmt in FORMATS:
        for opts in [{"min_length": DEFAULT}, {"max_length": DEFAULT + 1}, {"max_length": MOST},
                     {"min_length": MOST, "max_length": MOST}, {"length": DEFAULT}, {"length": DEFAULT + 1},
                     {"length": MOST}, {"length": MOST, "max_length": MOST},
                     {"min_length": DEFAULT + 1, "length": DEFAULT + 1}]:  # fmt: skip
            w.value(cases, family, f"{fmt}.write-bounds", fmt, b"M", opts)
    # A text beyond ASCII, whose code points, UTF-8 octets, UTF-16 units and octets counted from its
    # size all differ, under each option at the octets counted and either side: refused for the
    # option, judged first, with the octets as its count, or kept by them and refused for its
    # character.
    for fmt in FORMATS:
        wide = "\U0001f600"
        stem = {"base32": "MZXW6Y" + wide + "=", "base16": "4" + wide * 2 + "d"}.get(
            fmt, "TW" + wide + "="
        )
        held = counted(fmt, stem)
        sizes = [{"length": held}, {"length": held + 1}, {"min_length": held + 1},
                 {"max_length": held}] + ([{"max_length": held - 1}] if held else [])  # fmt: skip
        sizes += [{"length": held - 1}] if held else []
        for opts in sizes:
            w.read(cases, family, f"{fmt}.count", fmt, stem, opts)


# ltr8-io/ltr8-bytes#54: the reason and the index of a text a port may hand to its host's decoder.

LONG = (20, 24, 28, 60, 64, 68)


def long_texts(w: Writer) -> None:
    family = "long-texts"
    cases = w.family(
        family,
        "Base64 and base64url texts of whole quanta, of 20, 24, 28, 60, 64 and 68 characters:"
        " accepted, and refused for a character outside the alphabet, for misplaced padding and"
        " for a character after the padding, in the first quantum, inside and in the last; and as"
        " many octets that are no UTF-8, refused in the same places.",
    )
    for fmt in UNPADDED:
        foreign = {"base64": "-", "base64url": "+"}[fmt]
        for n in LONG:
            whole = "TWFu" * (n // 4)
            mid = 4 * (n // 8)  # the start of a quantum inside the text

            def put(at: int, part, base=whole) -> str | bytes:
                return base[:at] + part + base[at + len(part) :]

            texts = [whole, put(0, "!"), put(mid + 1, "!"), put(n - 1, "!"), put(n - 1, foreign),
                     put(mid + 2, "\u00e9"), put(0, "="), put(1, "="), put(mid, "="),
                     put(mid, "TQ=A"), put(n - 4, "="), put(n - 3, "="), put(n - 2, "="),
                     put(0, "TQ=="), put(mid, "TWE="), put(n - 8, "TQ=="), put(n - 8, "TQ===")]  # fmt: skip
            for text in texts:
                w.read(cases, family, f"{fmt}.text-{n}", fmt, text)
            octets = whole.encode("ascii")
            last = put(n - 1, b"\xbf", octets)
            for text in [put(0, b"\xbf", octets), put(mid + 1, b"\xbf", octets), last,
                         put(n - 1, b"\xff", octets), put(0, b"=", last), put(mid, b"=", last),
                         put(n - 4, b"=", last), put(0, b"TQ==", last), put(mid, b"TWE=", last),
                         put(n - 8, b"TQ==", last)]:  # fmt: skip
                w.read(cases, family, f"{fmt}.octets-{n}", fmt, text)
    long_texts_complete(cases)


def where(reason: str, index: int, n: int) -> str:
    """Where a refusal of a text of ``n`` characters stands: in its first quantum, or for a
    character after the padding at the first place one can be; in its last; or inside."""
    if index < 4 or (reason == "TRAILING" and index == 4):
        return "first"
    return "last" if index >= n - 4 else "inside"


def long_texts_complete(cases: list[dict]) -> None:
    """Stops the writer unless each format has, at each length, a text accepted, and a refusal for
    each reason a long text can have, first, inside and last, as text and as octets."""
    found = set()
    for case in cases:
        _, characters = subject(case)
        kind = "octets" if "octets" in case else "text"
        refused = case.get("refused", {})
        if "accepted" in case:
            found.add((case["format"], characters, kind, "accepted", ""))
        elif "index" in refused:
            place = where(refused["reason"], refused["index"], characters)
            found.add((case["format"], characters, kind, refused["reason"], place))
    places = ("first", "inside", "last")
    wanted = {(fmt, n, "text", "accepted", "") for fmt in UNPADDED for n in LONG}
    for fmt, n, reason, place in itertools.product(
        UNPADDED, LONG, ("CHARACTER", "PADDING", "TRAILING"), places
    ):
        wanted.add((fmt, n, "text", reason, place))
        wanted.add((fmt, n, "octets", reason, place))
    if any(t - 4 not in LONG or t not in LONG for t in THRESHOLDS):
        raise SystemExit("long-texts: a threshold without a length just under it and at it")
    missing = sorted(wanted - found, key=str)
    if missing:
        raise SystemExit(f"long-texts: no case of {missing[:5]}")


# ltr8-io/ltr8-bytes#55: allow_missing_padding, proposed and not ruled. Each text is read twice,
# in two families with the same ids: with no option, as RFC 4648 reads it, and with the option set.

# The table of #55, with the answer it proposes under the option.
ISSUE = [("TWE", "4d61"), ("TQ", "4d"), ("TQ=", "4d"), ("T", ("LENGTH", None)),
         ("TWFuT", ("LENGTH", None)), ("TWFuT=", ("PADDING", 5)), ("TQ===", ("TRAILING", 4)),
         ("TWE==", ("TRAILING", 4)), ("aGVsbG8", "68656c6c6f"),
         ("uuueGVsbG8=", base64.b64decode("uuueGVsbG8==").hex())]  # fmt: skip
# RFC 7515 appendix C's example, and the header, the payload and the signature of its appendix
# A.1; RFC 9651 section 3.3.5's example, and the same with its padding left off.
RFC_TEXTS = ["A-z_4ME", "A+z/4ME", "eyJ0eXAiOiJKV1QiLA0KICJhbGciOiJIUzI1NiJ9",
             "eyJpc3MiOiJqb2UiLA0KICJleHAiOjEzMDA4MTkzODAsDQogImh0dHA6Ly9leGFtcGxlLmNvbS9pc19yb290Ijp0cnVlfQ",
             "dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk",
             "cHJldGVuZCB0aGlzIGlzIGJpbmFyeSBjb250ZW50Lg==", "cHJldGVuZCB0aGlzIGlzIGJpbmFyeSBjb250ZW50Lg"]  # fmt: skip


def missing_padding(w: Writer) -> None:
    plain = w.family(
        "missing-padding",
        "Base64 and base64url texts read with no option: a last quantum of each length with each"
        " number of padding characters to three, after whole quanta to either side of 24 and 64"
        " characters; more padding; a quantum and more after it; characters outside the alphabet"
        " in each place; the options of length; the table of ltr8-io/ltr8-bytes#55 and texts of"
        " RFC 7515 and RFC 9651; octets that are no UTF-8; and octets written, padded.",
    )
    chosen = w.family(
        "choice-missing-padding",
        "The texts and the writes of missing-padding with allow_missing_padding set, each under the"
        " id it has there; those of the table of ltr8-io/ltr8-bytes#55 with the option false; base32"
        " and base16 with it set, which make no parser, and false; and writes with it false.",
    )
    for fmt in UNPADDED:
        foreign = {"base64": "-_", "base64url": "+/"}[fmt]

        def both(group: str, text, options: dict | None = None, fmt: str = fmt) -> None:
            w.read(plain, "missing-padding", f"{fmt}.{group}", fmt, text, options)
            set_ = {**(options or {}), OPTION: True}
            w.read(chosen, "choice-missing-padding", f"{fmt}.{group}", fmt, text, set_)

        # The last quantum: no character to four and no `=` to three, and the two the option
        # admits with bits beyond the last octet set, after whole quanta short of 24 and of 64
        # characters and past each.
        shapes = [(data, pads) for data in ("", "T", "TQ", "TWE", "TWFu") for pads in range(4)]
        shapes += [("TR", 0), ("TR", 1), ("TR", 2), ("TWF", 0), ("TWF", 1)]
        for quanta in (0, 5, 6, 15, 16):
            for data, pads in shapes:
                both("last", "TWFu" * quanta + data + "=" * pads)
        # More `=` than any quantum takes.
        for data in ("", "T", "TQ", "TWE", "TWFu"):
            for pads in (4, 5, 6):
                both("runs", "TWFu" + data + "=" * pads)
        # A quantum, short or padded, and more after it.
        for head in ("T", "T=", "TQ", "TQ=", "TQ==", "TWE", "TWE=", "="):
            for tail in ("T", "TQ", "TQ=", "TWE", "TWFu", "="):
                both("within", head + tail)
        # A character outside the alphabet in every place, put in and put in place of one.
        for base in ("TWFuTQ", "TWFuTWE=", "TWFuT"):
            for at in range(len(base) + 1):
                both("character", base[:at] + "$" + base[at:])
            for at in range(len(base)):
                both("character", base[:at] + "$" + base[at + 1 :])
        # The other alphabet's two, a space, a line feed and one beyond ASCII: in a quantum before
        # the last, in place of the last character of the data, before the padding, and at the end.
        for base in ("TWFuTQ", "TWFuTWE="):
            data = len(base.rstrip("="))
            for c in foreign + " \n\u00e9":
                texts = [base[:1] + c + base[2:], base[: data - 1] + c + base[data:],
                         base[:data] + c + base[data:], base + c]  # fmt: skip
                for text in dict.fromkeys(texts):
                    both("other", text)
        # About the lengths from which a port may hand a text to its host's decoder.
        for quanta in (5, 6, 15, 16):
            for tail in ("TQ", "TQ=", "TWE"):
                text = "TWFu" * quanta + tail
                mid = 4 * (quanta // 2)
                for item in [text, "$" + text[1:], text[: mid + 1] + "$" + text[mid + 2 :],
                             text[:mid] + "=" + text[mid + 1 :], text[:mid] + "TQ==" + text[mid + 4 :],
                             text[:-1] + "$", text + "=="]:  # fmt: skip
                    both("long", item)
        # The options of length, which count the octets from the text's size, at each bound.
        for text in ("", "TQ", "TQ=", "TWE", "TWFuTWE", "T", "TWFuT", "TQ===", "TWFuT=", "TW$",
                     "$WFuT", "TWFu" * 6 + "TQ", "TWFu" * 16 + "TWE"):  # fmt: skip
            held = counted(fmt, text)
            sizes = [{"length": held}, {"length": held + 1}, {"min_length": held + 1},
                     {"max_length": held}] + ([{"max_length": held - 1}] if held else [])  # fmt: skip
            for opts in sizes:
                both("sized", text, opts)
        # #55's table, and the texts of RFC 7515 and RFC 9651.
        for text, _ in ISSUE:
            both("issue", text)
        for text in RFC_TEXTS:
            both("rfc", text)
        # Octets that are no UTF-8, the length counted as the README counts them.
        stem = b"TWFu"
        for text in [b"TQ\xbf", b"TWE\xbf", b"T\xbf", b"\xbfQ", b"TWFu\xbf", b"TWFuT\xbf",
                     b"TWFuT\xbf=", b"TQ=\xbf", b"TQ\xbf=", b"TWE=\xbf", b"TQ==\xbf", b"TQ\xe2\x82",
                     b"TQ\xed\xa0\x80", b"\xc3", b"\xc3\xc3", b"\xc3\xc3\xc3", stem * 16 + b"TQ\xbf",
                     stem * 16 + b"\xbfQ", stem * 15 + b"TWE\xff", stem * 16 + b"T\xbf="]:  # fmt: skip
            both("octets", text)
        # The option given as false reads as the option unset.
        for text, _ in ISSUE:
            w.read(chosen, "choice-missing-padding", f"{fmt}.off", fmt, text, {OPTION: False})
    # A parser of base32 or base16 is not made with the option set, and is made with it false.
    for fmt, texts in [("base32", ["", "MY======", "MY", "MZXW6YQ"]), ("base16", ["", "4d", "4"])]:
        for opts in [{OPTION: True}, {OPTION: True, "max_length": 4}]:
            case = {"id": w.next_id("choice-missing-padding", f"{fmt}.set"), "format": fmt}
            chosen.append({**case, "options": opts, "refused": {"options": True}})
        for text in texts:
            w.read(chosen, "choice-missing-padding", f"{fmt}.off", fmt, text, {OPTION: False})
    # The writes: each value written with no option and with the option set, under the same ids,
    # and padded in both; and the option false in each format, written as with it unset.
    for fmt in UNPADDED:
        for data in (b"", b"M", b"Ma", b"Man", b"ManM", b"ManMa"):
            n = len(data)
            sizes = [{}, {"max_length": n}, {"length": n + 1}] + (
                [{"max_length": n - 1}] if n else []
            )
            for opts in sizes:
                w.value(plain, "missing-padding", f"{fmt}.write", fmt, data, opts)
                w.value(chosen, "choice-missing-padding", f"{fmt}.write", fmt, data,
                        {**opts, OPTION: True})  # fmt: skip
    for fmt in FORMATS:
        for data, opts in [(b"M", {}), (b"Ma", {}), (b"Ma", {"max_length": 1})]:
            w.value(chosen, "choice-missing-padding", f"{fmt}.write-off", fmt, data,
                    {**opts, OPTION: False})  # fmt: skip
    issue_answers(chosen)
    missing_padding_complete(plain, chosen)


def issue_answers(cases: list[dict]) -> None:
    """Stops the writer where an answer of #55's table is not the one it proposes."""
    by_text = {
        (c["format"], c["input"]): c
        for c in cases
        if c.get("options") == {OPTION: True} and "input" in c
    }
    for fmt in UNPADDED:
        for text, proposed in ISSUE:
            case = by_text[(fmt, text)]
            if isinstance(proposed, str):
                answer = case.get("accepted")
            else:
                answer = (case["refused"].get("reason"), case["refused"].get("index"))
            if answer != proposed:
                raise SystemExit(f"{fmt} {text!r}: {answer}, and #55 proposes {proposed}")


def subject(case: dict) -> tuple[list[int], int]:
    """A case's units, its code points or its octets, and its length in characters."""
    if "octets" in case:
        data = bytes.fromhex(case["octets"])
        return list(data), len(data.decode("utf-8", "replace"))
    units = lc.code_points(case["input"])
    return units, len(units)


def written_with(case: dict, twin: dict | None) -> tuple:
    """A write of ``choice-missing-padding`` against its twin: with the option set, the case of
    ``missing-padding`` of the same id, the same value and the other options, whose answer it
    gives, since a write pads always; with it false, a case of no twin, written as with it unset.
    Answers the class the write is of."""
    fmt, options = case["format"], case["options"]
    if options[OPTION] is False:
        rest = {k: v for k, v in options.items() if k != OPTION}
        if twin is not None or write_under(fmt, bytes.fromhex(case["value"]), rest)[0] != (
            "written" if "written" in case else "constraint"
        ):
            raise SystemExit(f"{case['id']}: not written as with the option unset")
        return (fmt, False, "written" if "written" in case else "refused")
    rest = {k: v for k, v in options.items() if k != OPTION}
    if twin is None or twin["value"] != case["value"] or twin.get("options", {}) != rest:
        raise SystemExit(f"{case['id']}: no write of missing-padding of the same value")
    if {k: v for k, v in case.items() if k not in ("id", "options")} != {
        k: v for k, v in twin.items() if k not in ("id", "options")
    }:
        raise SystemExit(f"{case['id']}: written otherwise than with the option unset")
    if "written" in case:
        return (fmt, True, len(case["value"]) // 2 % 3)
    return (fmt, True, case["refused"]["constraint"])


def missing_padding_complete(plain: list[dict], chosen: list[dict]) -> None:
    """Stops the writer unless the two families hold the same texts under the same ids, and the
    option's cases hold every class the README names: each length of the last quantum with each
    number of `=` below 24 characters, from 24 to 64 and past 64; the trailing bits of each
    quantum the option admits, zero and not, in each of the three; a character outside the alphabet
    before the last quantum, in it and after a `=`, in a text whose length is refused and in one
    whose is not; the other alphabet's characters, a space, a line feed and beyond ASCII; each
    reason and each constraint, and the reasons as octets; #55's table with the option false,
    answered as with it unset; and of base32 and base16, the option set making no parser and
    false making one."""
    twins = {c["id"].split(".", 1)[1]: c for c in plain}
    unset = {(c["format"], c["input"]): c for c in plain if ".issue." in c["id"]}
    others = set()
    writes = set()
    for case in chosen:
        name = case["id"].split(".", 1)[1]
        if "value" in case:
            writes.add(written_with(case, twins.pop(name, None)))
            continue
        if case["format"] not in UNPADDED:
            refuses = case.get("refused") == {"options": True}
            others.add((case["format"], case["options"][OPTION], refuses))
            continue
        if case["options"].get(OPTION) is False:
            twin = unset.pop((case["format"], case["input"]), None)
            if twin is None or {**twin, "id": case["id"], "options": case["options"]} != case:
                raise SystemExit(f"{case['id']}: not answered as #55's text with the option unset")
            continue
        twin = twins.pop(name, None)
        rest = {k: v for k, v in case["options"].items() if k != OPTION}
        if twin is None or subject(twin) != subject(case) or twin.get("options", {}) != rest:
            raise SystemExit(f"{case['id']}: no case of missing-padding of the same text")
    if twins:
        raise SystemExit(f"missing-padding: {sorted(twins)[:5]} not read with the option")
    if unset:
        raise SystemExit(f"choice-missing-padding: {sorted(unset)[:5]} not read with it false")
    for fmt in ("base32", "base16"):
        if not {(fmt, True, True), (fmt, False, False)} <= others:
            raise SystemExit(f"choice-missing-padding: {fmt} with the option set or false missing")
    wanted_writes = {(fmt, True, rest) for fmt in UNPADDED for rest in range(3)}
    wanted_writes |= {
        (fmt, True, broken) for fmt in UNPADDED for broken in ("max_length", "length")
    }
    wanted_writes |= {(fmt, False, "written") for fmt in FORMATS}
    if wanted_writes - writes:
        raise SystemExit(
            f"choice-missing-padding: no write of {sorted(wanted_writes - writes)[:5]}"
        )
    found = set()
    for case in chosen:
        options = case["options"]
        if not options.get(OPTION) or case["format"] not in UNPADDED or "value" in case:
            continue
        fmt = case["format"]
        units, characters = subject(case)
        refused = case.get("refused", {})
        kind = refused.get("reason") or refused.get("constraint") or "accepted"
        found.add((fmt, "answer", "octets" if "octets" in case else "text", kind))
        run = 0
        while run < len(units) and units[-1 - run] == PAD:
            run += 1
        body = units[: len(units) - run]
        band = "short" if characters < 24 else "long" if characters < 64 else "longer"
        if options == {OPTION: True} and all(value_of(fmt, c) >= 0 for c in body):
            found.add((fmt, "shape", (characters - run) % 4, min(run, 4), band if run < 4 else ""))
            if "accepted" in case:
                zero = case["written"].rstrip("=") == lc.as_text(case["input"]).rstrip("=")
                found.add((fmt, "bits", (characters - run) % 4, run, zero, band))
        bad = [i for i, c in enumerate(units) if c != PAD and value_of(fmt, c) < 0]
        if options == {OPTION: True} and bad:
            i = bad[0]
            last = 4 * ((len(body) - 1) // 4) if body else 0
            place = "after" if PAD in units[:i] else "before" if i < last else "within"
            found.add((fmt, "character", place, kind if kind == "LENGTH" else "found"))
            for c in units:
                if c > 0x7F:
                    found.add((fmt, "other", "beyond-ascii"))
                elif value_of(fmt, c) < 0 and c != PAD:
                    found.add((fmt, "other", chr(c)))
    wanted = set()
    for fmt in UNPADDED:
        bands = ("short", "long", "longer")
        for rest, run, band in itertools.product(range(4), range(4), bands):
            wanted.add((fmt, "shape", rest, run, band))
        wanted |= {(fmt, "shape", rest, 4, "") for rest in range(4)}
        for (rest, run), zero, band in itertools.product(
            [(2, 0), (2, 1), (2, 2), (3, 0), (3, 1)], (True, False), bands
        ):
            wanted.add((fmt, "bits", rest, run, zero, band))
        for place, kind in itertools.product(("before", "within", "after"), ("LENGTH", "found")):
            wanted.add((fmt, "character", place, kind))
        other = {"base64": "-_", "base64url": "+/"}[fmt]
        wanted |= {(fmt, "other", c) for c in [*other, " ", "\n", "beyond-ascii"]}
        kinds = ("accepted", "LENGTH", "CHARACTER", "PADDING", "TRAILING", *sorted(LENGTHS))
        wanted |= {(fmt, "answer", "text", kind) for kind in kinds}
        wanted |= {(fmt, "answer", "octets", kind) for kind in ("LENGTH", "CHARACTER", "PADDING")}
    missing = sorted(wanted - found, key=str)
    if missing:
        raise SystemExit(f"choice-missing-padding: no case of {missing[:5]}")


# The choices the README lists, and the cases resting on each: read the other way, the verdict,
# the octets, the text written, or the reason and the index, differ.


def judged(case: dict, reading) -> tuple:
    """The answer a reading gives a case: the constraint its options break, or the reading's."""
    units, characters = subject(case)
    broken = constraint(case.get("options", {}), count(case["format"], units, characters))
    if broken:
        return ("refused", "constraint", broken)
    return reading(case["format"], units, characters)


def is_set(case: dict) -> bool:
    return case.get("options", {}).get(OPTION) is True


def reason_of(case: dict) -> str | None:
    return case.get("refused", {}).get("reason")


def rests_lower_case(case: dict) -> bool:
    """A base16 text written with a letter: of a value read, or of a ``value``."""
    return (
        case["format"] == "base16"
        and "written" in case
        and bool(re.search("[a-f]", case["written"]))
    )


def rests_trailing_bits(case: dict) -> bool:
    if case["format"] == "base16" or "accepted" not in case:
        return False
    return lc.as_text(case["input"]).rstrip("=") != case["written"].rstrip("=")


def rests_still_refused(case: dict) -> bool:
    if not is_set(case) or case["format"] not in UNPADDED or "value" in case:
        return False
    if reason_of(case) in ("LENGTH", "PADDING", "TRAILING") or rests_trailing_bits(case):
        return True
    read = judged(case, lambda f, u, n: scan(f, u, n, allow=True))
    return judged(case, scan_other_alphabet) != read


def rests_reasons(case: dict) -> bool:
    if "input" not in case and "octets" not in case:
        return False
    if is_set(case):
        return reason_of(case) in ("LENGTH", "PADDING", "TRAILING")
    if case["format"] not in UNPADDED or reason_of(case) != "LENGTH":
        return False
    # Refused for its length with the option off, and admitted with it on: the text the family's
    # rule would refuse with a reason and an index, where #55 keeps LENGTH and no index.
    units, characters = subject(case)
    return scan(case["format"], units, characters, allow=True)[0] == "accepted"


def rests_order(case: dict) -> bool:
    if not is_set(case) or case["format"] not in UNPADDED or "value" in case:
        return False
    read = judged(case, lambda f, u, n: scan(f, u, n, allow=True))
    others = (scan_length_last, scan_length_before_run, scan_length_whole)
    return any(judged(case, other) != read for other in others)


def rests_other_formats(case: dict) -> bool:
    return OPTION in case.get("options", {}) and case["format"] not in UNPADDED


def rests_lengths(case: dict) -> bool:
    """A text read under the option and a length; a write counts the octets it is given, whatever
    a read counts under the option."""
    if "value" in case:
        return False
    return is_set(case) and case["format"] in UNPADDED and bool(LENGTHS & case["options"].keys())


LENGTHS = frozenset({"length", "min_length", "max_length"})
# Each choice: its name, the cases resting on it, and its own family, whose cases it leaves out.
CHOICES = {
    "lower-case": (rests_lower_case, None),
    "trailing-bits": (rests_trailing_bits, "choice-trailing-bits"),
    "still-refused": (rests_still_refused, None),
    "reasons": (rests_reasons, None),
    "order": (rests_order, None),
    "lengths": (rests_lengths, None),
    "other-formats": (rests_other_formats, None),
}


def choices(suite: list[lc.Family]) -> dict[str, list[str]]:
    """The ids of the cases resting on each choice the README lists, in the order of its rows."""
    found: dict[str, list[str]] = {name: [] for name in CHOICES}
    for family in suite:
        for case in family.cases:
            for name, (rests, own) in CHOICES.items():
                if family.name != own and rests(case):
                    found[name].append(case["id"])
    return found


if __name__ == "__main__":
    lc.main_write(HERE, families)
