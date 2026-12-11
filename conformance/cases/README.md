# The conformance suite

This directory is the conformance suite of ltr8-bytes: cases of texts, octets and answers, in JSON,
that every port must answer as stated. Each port has one test, its reader, that reads every file
here and checks every case against the library. This README is everything a reader's author needs.
Its first sections are the contract every ltr8 hub's suite shares, held byte for byte with
ltr8-io-standards' `docs/case-format.md`; the later ones are this hub's formats, options, values,
reasons and families.

A port reads the suite at a hub commit it pins. Until the library moves to its ports, the TSON
implementations, which build it first, read this directory from a sibling checkout.

<!-- common: begin -->
## Discovery

The suite is every regular file in this directory whose name ends in `.json`, matched
case-sensitively, and nothing in its subdirectories. There is no manifest and no order: a reader
lists the directory, reads each such file, and runs every case in it. A file of another name, this
README among them, is no part of the suite. Each of these is a fault: an entry whose name ends in
`.json` that is not a regular file, a directory or a symbolic link among them; a suite of no file;
a suite whose files hold no case.

## A file

A file is ASCII alone: every byte is a printable ASCII character (0x20 to 0x7E) or a line feed
(0x0A), and there is no byte order mark. It is strict JSON (RFC 8259): no object holds a key
twice, no number is `NaN` or `Infinity`, and nothing follows the object but its final line feed.
`null` appears nowhere. A reader's JSON parser may keep the last of a repeated key, so a reader is
not asked to catch one: the hub's own checker does, and a port reads a pinned commit that passed
it.

A file is one JSON object with exactly these keys:

- `family`: a string equal to the file's name without `.json`.
- `about`: a string, one sentence ending in `.`, saying what the family aims at.
- `cases`: an array of cases, possibly empty.

The layout of a file is fixed, so that a port's test may read a file, write it back as text of its
own, and compare the two. A file is these lines, each ended by a line feed:

- `{"family": F, "about": A, "cases": [`, where `F` and `A` are the two strings;
- each case, one a line, each line but the last ended by `,` before its line feed;
- `]}`.

Within a line, `, ` separates the members of an object or an array, `: ` follows a key, and there
is no other space outside a string. The keys of a case, and of a refusal, are in the order this
README lists them; the keys of every other object, `options` and each object within a value, are
in ascending order of their names, compared as ASCII. A number is an integer, written in decimal
digits with `-` before a negative one, no leading zero, no fraction and no exponent, and its
magnitude is at most 9007199254740991 (2^53 - 1): a quantity that can be larger is a string, in the
form the hub's README states. In a string, `"` and `\` are written `\"` and `\\`; backspace, form
feed, line feed, carriage return and tab `\b`, `\f`, `\n`, `\r` and `\t`; every other character
below U+0020 or above U+007E `\uXXXX`, in four lower-case hexadecimal digits, a supplementary
character as the two escapes of its UTF-16 surrogate pair; every other character, `/` among them,
as itself. This is what Python's `json.dumps` writes with `ensure_ascii=True` and its default
separators. A reader's JSON parser decodes every escape alike, and judging a case needs none of
this layout.

## A case

A case is a JSON object with these keys, in this order:

- `id`: a string `FAMILY.NAME`, where `FAMILY` is its file's family and `NAME` matches
  `[a-z0-9-]+(\.[a-z0-9-]+)*`. An id is unique in the whole suite and never reused for another
  case. A reader reports a failure by it.
- `format`: a string, the question asked: one of the formats this README's table lists. A format
  reads a text to a value, writes a value as text, or both.
- `options`: absent, or an object of the options the question is asked under, each named and
  valued as this README's table of options says for the format. An option the object does not
  name is unset. Which reads the question is asked of follows from it (Judging a case).
- At most one of:
  - `input`: a text value (below), read by the format.
  - `octets`: a string of lower-case base16 digits, the octets read by a format this README says
    reads octets. It is used only where the octets are no UTF-8 of a text; a text's octets are
    stated as its `input`.
  - `value`: a value, in the shape this README gives the format, written by it.
- Then:
  - with `input` or `octets`, exactly one of `refused` and `accepted`, and `written` beside
    `accepted` exactly when this README says the format writes;
  - with `value`, exactly one of `refused` and `written`;
  - with none of the three, `refused`, holding `options`: the options build no parser.
- `refused`: an object with exactly one of these, in this order:
  - `reason`, a string, one of the format's reasons in this README, and `index`, an integer of
    zero or more. With `input` or `octets`, the port refuses the text with its syntax refusal, of
    that reason, at that index, and `index` is absent exactly where this README says the reason
    names no position. With `value`, the port's writer refuses the value with its refusal of that
    reason, and `index` is absent: a value has no position.
  - `constraint`, a string, the name of the option the value read breaks, as `options` names it,
    or of a rule this README lists for the format: one its parser holds every value to, which no
    option sets. The text is of the format, and the port refuses its value with its constraint
    refusal, naming that option or rule.
  - `options`, the value `true`: building a parser with the case's options is refused.
- `accepted`: the value read, in the shape this README gives the format. A format that asks only
  whether a text is of it reads no value, and its `accepted` is `true`.
- `written`: a text value, the text the format writes for the value: the value read, for a case
  with `input` or `octets`, or `value`.

## Text values

A text value is a sequence of Unicode code points, written in one of two ways:

- a JSON string, whose escapes the reader's JSON parser decodes. A string never holds a lone
  surrogate, escaped or not; a surrogate pair's escapes denote the one supplementary code point
  they encode.
- exactly when the text holds a lone surrogate (a code point from U+D800 to U+DFFF), a JSON array
  of its code points, each an integer from 0 to 1114111 (0x10FFFF). An array never holds a high
  surrogate directly followed by a low one.

"Exactly when" holds both ways: an array that holds no lone surrogate, the empty array among them,
is a fault, and so is a string that holds a lone surrogate. A port whose string type cannot hold a
lone surrogate declares that it lacks the capability `lone_surrogates` (below).

## Indexes and lengths

An index counts the code points of the text read from its start, the first being 0, a
supplementary character counting as one; the end of the text is its length. Where the input is
`octets`, or a port reads a case's `input` as its UTF-8 octets, the index counts octets instead:
the octet index of the code-point index `i` is the length of the UTF-8 encoding of the text's
first `i` code points. A port whose own index counts another unit, UTF-16 units in Java and
JavaScript or octets in Go and Rust, converts it before comparing. The conversion is exact: an
index stands before a character or at the end, never inside one.

A length a format judges a text by, a whole number of quanta or a maximum, counts code points too,
unless this README says otherwise for the format. Most texts are ASCII, where every unit agrees. A
length an option states is another: it counts the value's own unit, which this README names for
the option, and not the text's.

## Judging a case

A case with no `options` is asked of every read the port has for the format: its plain reads and a
parser made with no option. A case with `options` is asked of the parser made with them alone. Of
each, the reader asks the question through every entry point it gives the format: the read that
refuses by raising, each read that answers without raising (an optional, a boolean), and a read of
a range of a larger text where the port has one, the index then counted from the start of the
larger text. It holds each to the case:

- **Refused, with a reason.** The raising read raises the port's syntax refusal for the format,
  whose reason is the case's and whose index is the case's, or has none where the case states
  none. Every other entry point refuses. A port that gives the format no raising read, only a
  boolean or an optional, is held to the verdict alone: the reason, which this README then names
  itself, and the index are checked only where this README says how the port answers them.
- **Refused, with a constraint.** The raising read raises the port's constraint refusal, naming
  the case's option or rule. Every other entry point refuses.
- **Refused, the options.** Building the parser with the case's options is refused. This is a
  verdict alone: a case never states why options admit nothing, and the names a port gives to why
  are its own, in its language's idiom.
- **Accepted.** Every entry point accepts, and the value read equals `accepted` as this README says
  for the format. Where the case holds `written`, the port's writer for the format, given the value
  read, writes exactly that text.
- **A value.** The reader makes the port's value from `value`, as this README says, and writes it:
  the text is exactly `written`, or the writer refuses with the reason `refused` names.

Raising anything else, a refusal of another type or reason, or any abnormal end, fails the case.
A case passes when all of this holds. Where this README allows a port another answer, a rule that
names the port's entry in the hub's `docs/differences.md` and allows that and nothing wider, a
reader holds the port to the rule.

## Capabilities

A capability is a question some cases ask that a port may be unable to ask. A case's content marks
each capability it asks, and there are three kinds:

- `octets`: a case holding `octets`. Reading octets is optional for a port.
- `lone_surrogates`: a case whose `input` or `written` is an array of code points.
- a writer's reason, named as the reason is: a `value` case refused for that reason. A port whose
  value cannot hold what the writer refuses for that reason lacks it.

The hub's README lists each capability a case of its suite marks, under the heading
`## The capabilities`, in a table of one row a capability: its name in backquotes, then the number
of cases it marks. A port declares each capability it lacks, and the hub's `docs/differences.md`
states each port's declarations. A reader is given its port's declarations. It skips exactly the
cases a declaration marks, and judges every other. A declaration that marks no case of the suite
fails the reader, and so does a skip that no declaration marks. No other case is skipped.

## Families

A family's name says the format it asks and what it aims at. A family whose answers rest on a
choice the library makes where its standard leaves one open, or on a place where the library
departs from its standard, is named `choice-…`, and its row in this README's table names the
document that makes the choice. Every other family's answers are the standard's.

A case on which a port and the standard, or the suite's own derivation, disagree is not in the
suite. It is in `../disputed/`, laid out as a family's file, each case holding after its other keys
a `dispute`: a string saying what each side answers and the clause of the standard. No reader reads
that directory; it waits for the owner's ruling, and then moves into the suite or out of the hub.

## When the suite and a reader disagree

A reader fails, as a fault of the suite and not as a case, on anything this README does not
describe:

- in the directory: an entry whose name ends in `.json` that is not a regular file; no file; no
  case in any file;
- in a file: a byte that is neither printable ASCII nor a line feed, or a byte order mark; a breach
  of strict JSON, where the reader's parser can tell; `null`; a `family` that is not the file's
  name;
- a key this README does not name, in a file, a case or a refusal; a key it requires that is
  missing; a case holding two of `input`, `octets` and `value`, or two of `refused`, `accepted` and
  `written` where one is allowed;
- a value of the wrong kind: a number that is no integer, a string holding a lone surrogate, an
  array of code points holding none, an `octets` that is no lower-case base16;
- a format, an option, a reason or a constraint this README does not list for the format;
- an id not of the form `FAMILY.NAME` of its file's family, or an id that appears twice.

A fault in a file fails the reader. Whether it goes on to judge that file's well-formed cases is
its own choice; it judges every other file.

## What a reader reports

A reader reports how many files it read, how many cases it ran, how many passed, how many it
skipped for each capability its port declares, each fault with its file, and, for each case that
failed, its id and what differed: the expected and the actual verdict, reason, index, constraint,
value or text, and the entry point that answered so. It passes only when no case failed and the
suite held no fault.
<!-- common: end -->

## The formats

Each format reads a text to octets and writes octets as text. Every accepted case holds `written`.

| Format | RFC 4648 | Alphabet | Quantum | Padding |
|---|---|---|---|---|
| `base64` | section 4 | `A`-`Z` `a`-`z` `0`-`9` `+` `/` | 4 | the last quantum is 4 characters, 3 and `=`, or 2 and `==` |
| `base64url` | section 5 | `A`-`Z` `a`-`z` `0`-`9` `-` `_` | 4 | as base64 |
| `base32` | section 6 | `A`-`Z` `2`-`7` | 8 | the run of `=` that ends the text is 0, 1, 3, 4 or 6 long |
| `base16` | section 8 | `0`-`9` `A`-`F` `a`-`f` | 2 | none |

- **A value** is the octets, written as lower-case base16, two digits an octet, the empty string
  for none. `accepted` and `value` are such strings.
- **A text** holds the encoding's alphabet and its padding and nothing else: a space, a line break,
  a character beyond ASCII and a character of another alphabet are each refused, as RFC 4648
  section 3.3 requires. Base32 is upper case only; base16 is read in either case, mixed included
  (section 8 calls it case-insensitive).
- **The length** of a text, in code points, is a whole number of the format's quanta, and is judged
  before any character.
- **Base64 and base64url** are judged from the left: a `=` that begins a quantum, follows its first
  character, or follows its second without a second `=`, is misplaced, and so is any character
  after the padding. Each refuses the other's two characters.
- **Base32** is judged for its length, then for the run of `=` that ends it, then from the left, so
  a `=` before that run is a character outside the alphabet.
- **Bits beyond the last octet** in a final character need not be zero (RFC 4648 section 3.5 lets
  a decoder refuse them, and this library does not): `TR==` reads as the octet `TQ==` names. The
  `choice-trailing-bits` family holds these.
- **Writing** pads always, writes base32 in upper case and base16 in lower case. RFC 4648 section
  8's table writes base16 in upper case; the lower case is the library's choice, and every base16
  case's `written` rests on it.

## The reasons

| Reason | What is wrong | `index` |
|---|---|---|
| `LENGTH` | the length is not a whole number of quanta | absent |
| `CHARACTER` | a character outside the alphabet where one of it belongs | that character |
| `PADDING` | padding that cannot end the text: in base64 and base64url, misplaced within its quantum, at the quantum's first `=`; in base32, a run of a length section 6 has no quantum for, at the run's first `=` | as said |
| `TRAILING` | a character after the padding, in base64 and base64url | the first character after it |

Base32 gives no `TRAILING`, and base16 only `LENGTH` and `CHARACTER`.

A port that hands base64 or base64url to its host's own decoder, for speed, may refuse a text the
decoder refuses with a reason of its own that names no position, in place of the case's reason and
index, where `../../docs/differences.md` lists it as the port's difference, which says for which
texts. A reader accepts such a refusal as the case's verdict for those texts alone, and checks the
case's reason and index through an entry point the port scans itself.

## The options

A parser of any format takes these options, each an integer, each unset until given. They judge the
number of octets the text holds, once the text is of the format: a text not of the format is
refused for that first.

| Option | Admits | Constraint |
|---|---|---|
| `min_length` | at least this many octets | `min_length` |
| `max_length` | at most this many octets | `max_length` |
| `length` | exactly this many octets | `length` |

Where the octets break more than one, the constraint named is the first of `min_length`,
`max_length`, `length`. A parser is not built, and the case is `{"options": true}`, where an option
is negative, `min_length` is above `max_length`, or `length` is outside them: options that admit
nothing. Options are the library's own surface, which RFC 4648 does not speak of; their answers
are this README's.

## The families

| Family | Cases | What it aims at | Answers from |
|---|---:|---|---|
| [`alphabets`](alphabets.json) | 554 | Each ASCII character in a quantum of each format, of the alphabet or not | RFC 4648 sections 3.3, 4, 5, 6, 8 |
| [`beyond-ascii`](beyond-ascii.json) | 288 | Characters beyond ASCII in each place of a quantum, and added to one | section 3.3; the length in code points |
| [`choice-trailing-bits`](choice-trailing-bits.json) | 62 | Final characters with bits beyond the last octet set, accepted | the library's choice, under section 3.5 |
| [`first-fault`](first-fault.json) | 35 | Texts with two faults, refused for the one judged first | this README's order |
| [`lengths`](lengths.json) | 70 | Every length to three quanta and one more | sections 4, 5, 6, 8 |
| [`module-tables`](module-tables.json) | 48 | The refusals and reads the Java module's own tests state | as each case's format |
| [`octets`](octets.json) | 724 | Every octet value, every length to 20, long runs, base16 in each case | sections 4, 5, 6, 8; the text Python writes |
| [`options`](options.json) | 207 | `length`, `min_length`, `max_length` at their bounds, together, after a syntax refusal, and refused | this README |
| [`padding`](padding.json) | 141 | `=` in every place of a final quantum and the one before it, alone and in runs | sections 3.2, 4, 6 |
| [`rfc-vectors`](rfc-vectors.json) | 28 | RFC 4648 section 10's test vectors | section 10 |
| [`sampled`](sampled.json) | 600 | Texts drawn at random from each alphabet, `=` and a few others, to 64 characters | as each case's format |
| Total | 2,757 | | |

Every verdict and every value in the suite is computed twice: by `../tools/write_cases.py`'s own
scan, written from this README, and by Python's codecs (`binascii.a2b_base64` in strict mode,
`base64.b32decode`, `base64.b16decode`), which share nothing with it, and the text written by
Python's encoders. A case is written only where the two agree. The reason and the index are the
scan's, by the rules above; the RFC names neither.

## The tools

They are in [`../tools/`](../tools/) and need Python 3.11 or later and nothing else.

```bash
python3 conformance/tools/write_cases.py        # writes the families
python3 conformance/tools/write_cases.py --check
python3 conformance/tools/check.py              # the contract, the formats, this table, the writer
python3 conformance/tools/check.py --cases DIR  # another directory, without the writer
python3 conformance/tools/ltr8cases.py plant --kind answer --out DIR  # a copy with wrong answers
python3 conformance/tools/ltr8cases.py plant --kind layout --out DIR  # a copy with breaches
ruff check conformance/tools           # the lint, by tools/ruff.toml; it needs ruff
ruff format --check conformance/tools  # the layout, by the same
```

`ltr8cases.py` is ltr8-io-standards' shared code, copied byte for byte; it is changed there and
synced. A new case goes at the end of its group in `write_cases.py`, so that no id moves; a new
family is a new file here, written by the tool, with its row in the table above.
