# The conformance suite

This directory is the conformance suite of ltr8-bytes: cases of texts, octets and answers, in JSON,
that every port must answer as stated. Each port has one test, its reader, that reads every file
here and checks every case against the library. This README is everything a reader's author needs.
Its first sections are the contract every ltr8 hub's suite shares, held byte for byte with
ltr8-io-standards' `docs/case-format.md`; the later ones are this hub's formats, options, values,
reasons and families.

A port reads the suite at a hub commit it pins, or from a checkout this hub's checker has passed.

The cases are written to version 2 of the case format.

<!-- common: begin -->
## The version

This is version 2 of the case format. The version is raised when a reader written to the last one
would misread a case. The hub's README states the version its cases are written to on a line of
its own, before this contract, reading exactly `The cases are written to version N of the case
format.`, and the hub's checker holds that line to the version it checks. A reader states the
versions it reads. It finds that line first, and a suite with no such line, or of a version it
does not read, is refused as a fault whose message names the version found and the versions the
reader reads; no case of it is judged.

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
not asked to catch one: the hub's own checker does, and a port reads a pinned commit, or a checkout
the hub's checker has passed.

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
- `options`: absent, or an object of the options the question is asked under, each named and valued
  as this README's table of options says for the format. An option the object does not name is
  unset, and one this README gives a default then holds it. Which reads the question is asked of
  follows from the object (Judging a case). An option whose value is a list is the set the list
  holds, never a way of saying the option is unset. A list this README says admits what it holds
  admits nothing when it is empty, so no parser is made with it and the case refuses the options; a
  list that excludes what it holds excludes nothing when it is empty, and the parser is made as the
  options are written.
- At most one of:
  - `input`: a text value (below), read by the format.
  - `octets`: a string of lower-case base16 digits, the octets read by a format this README says
    reads octets. It is used only where the octets are no UTF-8 of a text; a text's octets are
    stated as its `input`.
  - `value`: a value, in the shape this README gives the format, written by it. A case that holds
    one holds no `options`, since a write is asked of no parser, unless this README says that the
    format's writer takes them.
- Then:
  - with `input` or `octets`, exactly one of `refused` and `accepted`, and `written` beside
    `accepted` exactly when this README says the format writes;
  - with `value`, exactly one of `refused` and `written`;
  - with none of the three, `refused`, holding `options`: the options build no parser.
- `refused`: an object with exactly one of these, in this order:
  - `reason`, a string, one of the format's reasons in this README, and `index`, an integer of
    zero or more. With `input` or `octets`, the port refuses the text with its syntax refusal, of
    that reason, at that index, and `index` is absent exactly where this README says the reason
    names no position. With `value`, the port's writer refuses the value, and `index` is absent: a
    value has no position. The reason is the case's name for why the value is refused, and a
    port's writer refusal need not carry it as data (Judging a case).
  - beside a `reason` and its `index`, possibly `value`, a text value. A case holds it only where
    this README says that a refusal of the format carries a value, and the value holds nothing made
    of the input, since a refusal holds nothing of it (Judging a case). The index is into the
    caller's own text.
  - `constraint`, a string, the name of the option broken, as `options` names it, which the case
    sets or which has a default; or of a rule this README lists for the format: one its parser
    holds every value to, which no option sets. The port refuses with its constraint refusal,
    naming that option or rule, and no index. What breaks it is the value read, from a text of the
    format, unless this README says that the constraint is on the text: then the text is refused
    for it whether or not it is of the format. A port names a constraint as it names the option or
    the rule, in its own casing: `allow_idn` is `ALLOW_IDN` or `allowIdn`, and nothing else.
  - `options`, the value `true`: building a parser with the case's options is refused.
- `accepted`: the value read, in the shape this README gives the format. A format that answers
  only whether a text is of it reads no value: its `accepted` is `true` where the text is of it
  and `false` where it is not, and its `refused` is only ever the options.
- `written`: a text value, the text the format writes for the value: the value read, for a case
  with `input` or `octets`, or `value`.

## Text values

A text value is a sequence of Unicode code points. Every string in a case is one: an `input`, a
`written`, and any string within a `value`, an `accepted` or an option. Each is written in one of
two ways:

- a JSON string, whose escapes the reader's JSON parser decodes. A string never holds a lone
  surrogate, escaped or not; a surrogate pair's escapes denote the one supplementary code point
  they encode.
- exactly when the text holds a lone surrogate (a code point from U+D800 to U+DFFF), a JSON array
  of its code points, each an integer from 0 to 1114111 (0x10FFFF). An array never holds a high
  surrogate directly followed by a low one.

"Exactly when" holds both ways: an array that holds no lone surrogate, the empty array among them,
is a fault where a text is, and so is a string that holds a lone surrogate. No shape a hub gives a
value holds an array of integers one of which is from 55296 to 57343 (U+D800 to U+DFFF) but as a
text, so a reader tells a text written as an array by its content. A port whose string type
cannot hold a lone surrogate declares that it lacks the capability `lone_surrogates` (below).

A text that holds a lone surrogate has no octets: no UTF-8 encodes it, and it is never read as
octets. An encoder that writes another character in its place, as JavaScript's `TextEncoder` writes
U+FFFD and Java's `String.getBytes` a question mark, gives the octets of another text, so a reader
that reads a case's `input` as its UTF-8 octets asks no such read of such an input.

## Indexes and lengths

An index counts the code points of the text read from its start, the first being 0, a
supplementary character counting as one; the end of the text is its length. Where the input is
`octets`, or a port reads a case's `input` as its UTF-8 octets, the index counts octets instead:
the octet index of the code-point index `i` is the length of the UTF-8 encoding of the text's
first `i` code points. A port whose own index counts another unit, UTF-16 units in Java and
JavaScript or octets in Go and Rust, converts it before comparing. The conversion is exact: an
index stands before a character or at the end, never inside one. A port's index that falls
outside the text, or inside a character, fails the case: the reader never reads it as no index.
A refusal's index is into the text read, the caller's own, whether or not the refusal holds a
`value`.

A length a format judges a text by, a whole number of quanta or a maximum, counts code points too,
unless this README says otherwise for the format. Most texts are ASCII, where every unit agrees. A
length an option states of the value counts the value's own unit, which this README names for the
option.

A length an option states of the text counts its code points too, in every port. A lone surrogate
counts one, and so does a surrogate pair. Where the input is `octets`, each well-formed character of
their UTF-8 counts one, and so does each maximal subpart of an ill-formed sequence (the Unicode
Standard, section 3.9), the one U+FFFD a decoder puts in its place: `E2 82` is one, and `ED A0 80`,
the octets of an encoded surrogate, three.

## Judging a case

A case with no `options` is asked of every read the port has for the format: its plain reads and a
parser made with no option. A case with `options` is asked of the parser made with them alone.
The questions a port may answer for a format are these, and the hub's `docs/surface.md` gives each
port's name for each:

- a read that raises a refusal;
- a read that answers nothing where it refuses, an absent value;
- a read that answers whether the text is of the format;
- a read of octets;
- a read of a range of a larger text, where both a refusal's index and an accepted read's end
  count from the larger text's start;
- the making of a parser from options;
- the judgement of a value by the options, which answers the option or rule it breaks, or none;
- why and where a text is refused, answered without raising;
- a write.

In a language that raises nothing, as Go and Rust, the read that raises a refusal is the one that
returns it as an error. What this contract says of a refusal raised holds of one returned.

A reader asks a case through every one of these its port has. A port that lacks a read of a range
or a refusal answered without raising skips no case for it, and declares nothing; a port that
cannot answer a case at all declares a capability (below). The reader holds each answer to the
case:

- **Refused, with a reason.** The raising read raises the port's syntax refusal for the format,
  whose reason is the case's and whose index is the case's, or has none where the case states
  none. Where this README says that a refusal of the format carries a value, it has the case's, or
  none where the case states none. The refusal answered without raising gives the same. Every other
  read refuses. A port that gives the format no raising read, only a boolean or an absent value, is
  held to the verdict alone.
- **Refused, with a constraint.** The raising read raises the port's constraint refusal, naming the
  case's option or rule, and the refusal answered without raising names the same. Every other read
  refuses. The judgement of the value names the same too. To have the value, the reader reads the
  text again with the case's options, leaving out each that names a constraint on the value. One
  that names a constraint on the text stays, and so does one that says how a text is read. The
  reader then asks the judgement of that value by all the case's options. It asks none where the
  constraint is on the text, since no value is judged, nor where no read of the port gives the
  value, as where each holds the rule that is broken.
- **Refused, the options.** Making the parser with the case's options is refused. This is a
  verdict alone: a case never states why options admit nothing, and the names a port gives to why
  are its own, in its language's idiom.
- **Accepted.** Every read accepts, and the value read equals `accepted` as this README says for
  the format; the judgement of it by the case's options names nothing. Where the case holds
  `written`, the port's writer for the format, given the value read, writes exactly that text. A
  format that answers whether answers `true` or `false` through every read, as `accepted` states.
- **A value.** The reader makes the port's value from `value`, as this README says, and writes it:
  the text is exactly `written`, or the writer refuses. A writer's refusal is held to the verdict
  alone: it is the port's own error, which need not carry the reason as data, and the reader fails
  the case only where the value is written.

What a read's refusal carries, by this contract, is its reason and its index, or its constraint, and
the value of a format whose refusals carry one. A refusal holds nothing of the input, in every port,
and is safe to log. Its message states the reason, the index, counted in the caller's own text, and
a length or a count. No message, field or cause holds a character or an octet of the input, quoted
or otherwise: no field returns the text, and no refusal keeps a host's error as its cause. An
argument the caller gave, a limit, an index or a code point, is outside the rule. A caller that
shows its text quotes it itself, with ltr8-unicode-units' quotation. The words of a message are each
port's own, and no case states them. Raising anything else, a refusal
of another type or reason, or any abnormal end, fails the case. A case passes when all of this
holds. Where this README allows a port another answer, a rule that names the port's entry in the
hub's `docs/differences.md` and allows that and nothing wider, a reader holds the port to the rule.

## Capabilities

A capability is a question some cases ask that a port may be unable to ask. A case's content marks
each capability it asks, and there are four kinds:

- `octets`: a case holding `octets`. Reading octets is optional for a port.
- `lone_surrogates`: a case holding a text written as an array of code points, anywhere.
- a writer's reason, named as the reason is: a `value` case refused for that reason. A port whose
  value cannot hold what the writer refuses for that reason lacks it.
- a capability of the hub's own, which its README states in one sentence: what in a case's content
  marks it, and what a port lacks that cannot ask it.

The hub's README lists each capability a case of its suite marks, under the heading
`## The capabilities`, in a table of one row a capability: its name in backquotes, then the number
of cases it marks. A port declares each capability it lacks, and the hub's `docs/differences.md`
states each port's declarations. A reader is given its port's declarations. It skips exactly the
cases a declaration marks, and judges every other. A declaration that marks no case of the suite
fails the reader, and so does a skip that no declaration marks. No other case is skipped.

## A limit

A limit is a refusal that no option moves (`docs/limits.md` of ltr8-io-standards): its receiver
must store the value another way, or use another reader. The case format has no kind of refusal for
it.

- The hub's README lists its limits under `## The limits`, outside this contract. A table of
  `Refusal`, `Reads`, `What it holds` and `Bound` has a row for each: the reason or constraint in
  backquotes, and the formats it applies to. A hub with no limit says `No refusal of this library
  is a limit.` in its place. A second table, of `` `max_length` of ``, `Default` and `Ceiling`,
  gives the ceiling of each format that holds a `max_length`, eight times its default.
- A case refused for a limit states its refusal as any other: a `reason`, or a `constraint`.
- A reader maps the list onto its port's kind of refusal, and the cases need no other key.
- The hub's checker holds the list to the suite: each reason or constraint is one of each format
  the row reads, and a case of each format is refused with it; each ceiling is eight times its
  default; and each format with a `max_length` has a row.

## Families

A family's name says the format it asks and what it aims at. A family whose answers rest on a
choice the library makes where its standard leaves one open, or on a place where the library
departs from its standard, is named `choice-…`, and its row in this README's table names the
document that makes the choice. Where such a choice is met within a family of the standard's
answers, this README lists it instead, under the heading `## The choices`, in a table of one row a
choice whose last cell names, each in backquotes, the ids of the cases that rest on it; the hub's
checker holds each id to the suite. Every other answer is the standard's.

A case on which a port and the standard, or the suite's own derivation, disagree is not in the
suite. It is in `../disputed/`, laid out as a family's file, each case holding after its other keys
a `dispute`: a string saying what each side answers and the clause of the standard. No reader reads
that directory; it waits for the owner's ruling, and then moves into the suite or out of the hub.

## When the suite and a reader disagree

A reader fails, as a fault of the suite and not as a case, on anything this README does not
describe:

- in the README: no line stating the version, or a version the reader does not read;
- in the directory: an entry whose name ends in `.json` that is not a regular file; no file; no
  case in any file;
- in a file: a byte that is neither printable ASCII nor a line feed, or a byte order mark; a breach
  of strict JSON, where the reader's parser can tell; `null`; a `family` that is not the file's
  name;
- a key this README does not name, in a file, a case or a refusal; a key it requires that is
  missing; a case holding two of `input`, `octets` and `value`, or two of `refused`, `accepted` and
  `written` where one is allowed;
- a value of the wrong kind: a number that is no integer, a string holding a lone surrogate, an
  array of code points holding none where a text is, an `octets` that is no lower-case base16;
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
  before the text is parsed. It counts code points through every read, one of the text's UTF-8
  octets included, so `éAAA` is refused for its first character and not for its length.
- **A port whose string is octets**, as Go's is, or whose read takes either, as a read in Rust may,
  has one read for a text and its octets, and counts the characters in both as UTF-8 decodes them,
  each maximal subpart of an ill-formed sequence (Unicode section 3.9) one, as the one U+FFFD a
  decoder substitutes for it. Only a refused text needs the count, since an accepted one is ASCII,
  where an octet is a character.
- **Octets that are no UTF-8** are judged by the same rules and in the same order, and the
  `no-utf8` family holds them. The count of characters is for the length alone. Every other rule
  takes the octets one at a time, each in its own place. An octet beyond ASCII is outside every
  alphabet and is no `=`, whether it begins a character, continues one or does neither. The second
  `=` of a padding is the octet next after the first, and the run that ends a base32 text is of
  octets that are `=`. An index is that of the octet refused, so an octet from 80 to BF that
  continues nothing is refused at its own place. A whole character beyond ASCII among them is
  refused at its first octet. So `4` and then the octet BF are a base16 text of two characters, a
  right length, refused for `CHARACTER` at 1; `4` and then E2 82, a character cut short, are two as
  well, refused at 1; `4d` and then ED A0 80, an encoded surrogate, are five, three subparts, and
  refused for `LENGTH`; and BF alone is one character, and refused for `LENGTH`.
- **Base64 and base64url** are judged from the left: a `=` that begins a quantum, follows its first
  character, or follows its second without a second `=`, is misplaced, and so is any character
  after the padding. Each refuses the other's two characters. Under `allow_missing_padding` the
  last quantum's padding may be absent or short, as Missing padding says.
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
| `LENGTH` | the length is not a whole number of quanta; under `allow_missing_padding`, a text of 4n + 1 characters that does not end in `=` | absent |
| `CHARACTER` | a character outside the alphabet where one of it belongs | that character |
| `PADDING` | padding that cannot end the text: in base64 and base64url, misplaced within its quantum, at the quantum's first `=`, and under `allow_missing_padding` a single `=` after two characters only where something follows it; in base32, a run of a length section 6 has no quantum for, at the run's first `=` | as said |
| `TRAILING` | a character after the padding, in base64 and base64url | the first character after it |

Base32 gives no `TRAILING`, and base16 only `LENGTH` and `CHARACTER`.

Every port gives each case's reason and index, through every read that refuses with them, and no
reader allows another. A port that hands base64 or base64url to its host's own decoder, for speed,
gives the same: where the decoder refuses, it reads the text again by its own scan, for the reason
and the index (ltr8-io/ltr8-bytes#54). A read that answers whether, or answers nothing, gives
neither, and need not scan. The `long-texts` family holds texts of whole quanta on either side of
the lengths from which a port hands a text to its decoder, 24 characters and 64 octets, refused for
each reason in the first quantum, inside and in the last.

## What a refusal holds

A refusal holds nothing of the text, in every port: the contract's Judging a case states the rule.
Base64 is how keys and tokens travel, so a refusal here is safe to log, and a caller that shows its
text quotes it itself.

## The options

A parser of any format takes the first three options, each an integer of octets, and judges the
number of octets the text holds. They are judged before the text is parsed, so a text they refuse is
refused for that, whatever else is wrong with it. A parser of base64 and base64url takes the fourth
as well, a boolean, which Missing padding describes; a parser of base32 or base16 is made with it
only where it is `false`.

| Option | Admits | Where a case does not set it | Constraint |
|---|---|---|---|
| `min_length` | at least this many octets, 0 to 128 MiB | any number | `min_length` |
| `max_length` | at most this many octets, 0 to 128 MiB | 16 MiB, or 128 MiB where `length` is set | `max_length` |
| `length` | exactly this many octets, 0 to 128 MiB | any number | `length` |
| `allow_missing_padding` | in base64 and base64url, a last quantum whose padding is absent or short; in base32 and base16, set, nothing, and no parser is made | off | none: a text it does not admit is a syntax refusal |

16 MiB is 16,777,216 octets, and 128 MiB is 134,217,728. The default and the upper bound are the
library's own and no standard's: RFC 4648 bounds no text. A read of a range holds the range's text
alone. Writing is not limited.

**The number is counted from the size of the text**: its code points, or the characters of octets as
The formats counts them, less the `=` that end it, up to two in base64 and base64url, six in base32
and none in base16; that many characters of 6, 6, 5 and 4 bits hold the whole octets counted. The
options are the library's own, so they count code points, as every limit of an ltr8 library does
that no standard states in octets. For a text of the format it is the number of octets read. For any
other it decides alone whether the options or the form refuse the text: `TW$=` counts two, and is
refused for its `$` where `length` is 2 and for its length where `length` is 3. Every read counts
the same, one of octets included.

Where `length` is set and `max_length` is not, the maximum is 128 MiB, the most any option admits,
and it is judged as any maximum is (ltr8-io/ltr8-bytes#58). So a parser's maximum is always a
figure, and a refusal for `max_length` is handed it as its bound.

Where the number breaks more than one option, the constraint named is the first of `min_length`,
`max_length`, `length`. So under a `length` of 10 and no `max_length`, a text of 134,217,728 octets
is refused for `length`, with 10 as its bound, and one of 134,217,729 for `max_length`, with
134,217,728 as its bound. A parser is not built, and the case is `{"options": true}`, where an
option is negative or above 128 MiB, `min_length` is above `max_length`, set or not, or `length` is
outside them: options that admit nothing. A `max_length` of 0 admits the empty text.

A `length` needs no `max_length` beside it: it is a choice of one size, and a `min_length` is not.
Beside a `length` the maximum is 128 MiB, which no `length` is above. So a `length` of 20 MiB makes
a parser, and a `min_length` of 20 MiB makes one only with a `max_length` or a `length` of as much.

No case holds a text of 16 MiB or more. A case's text is its `input` or its `octets`, written out
whole, and the case format has no text that a reader makes. The suite states the two sizes by the
options that make a parser and those that make none. The maximum beside a `length` makes no parser,
and refuses no options, that the `length` alone does not, since a `length` is 128 MiB at most and
the `min_length` at least, and no case asks what a parser was made of. So no case tells that maximum
from none: every text the suite holds under a `length` and no `max_length` is far short of 128 MiB,
and is answered as it would be with no maximum. That a read refuses a text past a maximum is held by
each port's own tests, which make the text:

- with no option, 16,777,216 octets, read, and 16,777,217, refused for `max_length` with
  16,777,216 as its bound;
- with a `max_length` of 134,217,728, that many octets, read, and one more, refused for
  `max_length` with 134,217,728 as its bound;
- with a `length` below 134,217,728 and no `max_length`, 134,217,728 octets, refused for `length`
  with the `length` as its bound, and 134,217,729, refused for `max_length` with 134,217,728 as its
  bound.

A 0 is a number that a caller sets, and no option left out: a `max_length` or a `length` of 0 admits
the empty text alone. A language whose options are fields with a zero value tells the two apart, as
with a pointer in Go.

A port whose type for an option cannot hold a number that a case states cannot be given it, and that
is its refusal. Twelve cases state one below 0, `options.<format>.refused.1` to `.3` of each of the
four formats, which an unsigned integer cannot hold. Its reader passes those, as cases run and not
skipped, and asserts their number. Where a language lets a caller give what is no whole number, the
port refuses it as its language refuses a wrong argument. No case states that, and each port tests
it for itself.

Options are the library's own surface, which RFC 4648 does not speak of; their answers are this
README's.

## Missing padding

`allow_missing_padding` is an option of the parser of base64 and base64url, a boolean, and off where
a case does not set it. A parser of base32 or base16 is not made with it set, and the case is
`{"options": true}`; with it `false` the parser is made as without it, since a host whose options
are one type, as the TypeScript's object and the Go's `ParserOptions` are, cannot tell `false` from
unset. It is proposed in ltr8-io/ltr8-bytes#55 and not ruled, and so is every rule of this section
(`../../docs/surface.md`, What is ruled, and what awaits a ruling): the cases that rest on each are
listed under The choices.

Off, a text is read as the sections above read it. Set, a text is read as RFC 9651 section 4.2.7
reads a Byte Sequence, "synthesizing padding if necessary": as the text that `=` added at its end
makes a whole number of quanta. So `TQ` and `TQ=` read as `TQ==`, and `TWE` as `TWE=`. RFC 7515
appendix C pads a text of 4n + 2 and 4n + 3 characters the same, and refuses every text of 4n + 1
characters; here one of 4n + 1 characters that ends in `=` is read on, and refused at its first
fault. RFC 4648 section 3.2 leaves it to a specification that refers to it:
"Implementations MUST include appropriate pad characters at the end of encoded data unless the
specification referring to this document explicitly states otherwise."

A text read with it set is judged in this order, and the first rule it breaks is its refusal:

1. The options of length, as every text is (The options). The number of octets is counted as
   there, from the text's size less the `=` that end it, up to two.
2. Its length, counted as The formats count it. A text of 4n + 1 characters that does not end in
   `=` is refused for `LENGTH`, with no index: its last quantum is one character, which holds no
   octet. No other length is refused, and the empty text is no octets.
3. From the left, as The formats judge base64, but that a quantum the text ends within is whole:
   after two or three characters of the alphabet, or after two and one `=`. Each other fault is
   refused by the rules of The formats and The reasons, at the same place:
   - a character outside the alphabet, for `CHARACTER`;
   - a `=` that begins a quantum or follows its first character, for `PADDING`, and a single `=`
     after two characters that something other than a second `=` follows: `TQ=A` and `TQ=$` are
     refused at 2;
   - a character after the padding, for `TRAILING`, a `=` among them: `TQ===` and `TWE==` are
     refused at 4.

So a text with more than one fault is refused for its length where it is of 4n + 1 characters and
does not end in `=`, and for its first fault from the left otherwise. No index is past the caller's
text: a fault that the `=` added would make is one of length. The octets are those of the text with
its padding added, and bits beyond the last octet are read as with the option off (The formats).
Writing is unchanged: it pads always.

What a text answers after the whole quantum `TWFu`, with the option unset and set:

| Text | Unset | `allow_missing_padding` |
|---|---|---|
| `TWFu` | `4d616e` | the same |
| `TWFu=` | `LENGTH` | `PADDING` at 4 |
| `TWFu==` | `LENGTH` | `PADDING` at 4 |
| `TWFu===` | `LENGTH` | `PADDING` at 4 |
| `TWFuT` | `LENGTH` | the same |
| `TWFuT=` | `LENGTH` | `PADDING` at 5 |
| `TWFuT==` | `LENGTH` | `PADDING` at 5 |
| `TWFuT===` | `PADDING` at 5 | the same |
| `TWFuTQ` | `LENGTH` | `4d616e4d` |
| `TWFuTQ=` | `LENGTH` | `4d616e4d` |
| `TWFuTQ==` | `4d616e4d` | the same |
| `TWFuTQ===` | `LENGTH` | `TRAILING` at 8 |
| `TWFuTR` | `LENGTH` | `4d616e4d` |
| `TWFuTR=` | `LENGTH` | `4d616e4d` |
| `TWFuTR==` | `4d616e4d` | the same |
| `TWFuTWE` | `LENGTH` | `4d616e4d61` |
| `TWFuTWE=` | `4d616e4d61` | the same |
| `TWFuTWE==` | `LENGTH` | `TRAILING` at 8 |
| `TWFuTWE===` | `LENGTH` | `TRAILING` at 8 |
| `TWFuTWF` | `LENGTH` | `4d616e4d61` |
| `TWFuTWF=` | `4d616e4d61` | the same |
| `TWFuTQ=A` | `PADDING` at 6 | the same |
| `TWFuTQ=$` | `PADDING` at 6 | the same |
| `TWFuTWE=TWFu` | `TRAILING` at 8 | the same |
| `TWFu$` | `LENGTH` | the same |
| `TWFu$=` | `LENGTH` | `CHARACTER` at 4 |
| `TWFuT$` | `LENGTH` | `CHARACTER` at 5 |
| `$WFuT` | `LENGTH` | the same |
| `$WFuTQ` | `LENGTH` | `CHARACTER` at 0 |

A reader asks a case whose `options` set `allow_missing_padding` of a parser made with it, and asks
one that sets it to `false` the same, which answers as one that leaves it out. A port whose parser
has no such option declares that it lacks the capability `allow_missing_padding` (The capabilities)
and skips those cases; it never asks one of a parser made without the option.

## The capabilities

| Capability | Cases | A port lacks it where |
|---|---:|---|
| `octets` | 755 | its reads take a string, and none takes octets |
| `lone_surrogates` | 64 | its string cannot hold a lone surrogate, or is octets |
| `allow_missing_padding` | 927 | its parser of base64 and base64url has no option `allow_missing_padding` |

`allow_missing_padding` is this hub's own: it marks a case whose `options` name
`allow_missing_padding`, set or `false`, every case of `choice-missing-padding`, of base32 and
base16 among them. Forty of them hold `octets` as well, so a port that lacks both skips 1,642
cases, not 1,682: the counts of the table are each capability's own.

## The limits

A limit is a refusal that no option moves, by the owner's rule of 2026-12-16
(ltr8-io-standards `docs/limits.md`): its receiver must store the value another way, or use
another reader. A case refused for a limit states its refusal as any other, and a reader maps
this list onto its port's kind of refusal.

No refusal of this library is a limit.

`max_length` is a constraint, which a caller raises up to its ceiling. A text over a
`max_length` at its ceiling can be moved no further.

| `max_length` of | Default | Ceiling |
|---|---:|---:|
| `base64`, `base64url`, `base32`, `base16`, in octets decoded | 16 MiB | 128 MiB |

## The choices

A choice the library makes where RFC 4648 leaves one open, met within families of the standard's
answers; and each point of ltr8-io/ltr8-bytes#55 beyond the option itself, which
`choice-missing-padding` holds whole. Each row names every case of the suite whose answer rests on
its choice, but those of the choice's own `choice-` family: read the other way, the verdict, the
octets, the text written, or the reason and the index would differ. `check.py` holds each row to the
cases `write_cases.py` finds resting on it.

The rows of #55 are proposals that await the owner's ruling. Where one is ruled another way, the
cases to change are those its row names, and those of `choice-missing-padding` where the option
itself is. Base32 reads no missing padding, as #55 proposes, and the last row names the cases of
base32 and base16 given the option.

| Choice | Made by | Cases |
|---|---|---|
| base16 is written in lower case, where section 8's table writes upper case and section 8 calls the encoding case-insensitive | this README, The formats | `rfc-vectors.base16.3`, `rfc-vectors.base16.4`, `rfc-vectors.base16.5`, `rfc-vectors.base16.6`, `rfc-vectors.base16.7`, `alphabets.base16.in.11`, `alphabets.base16.in.12`, `alphabets.base16.in.13`, `alphabets.base16.in.14`, `alphabets.base16.in.15`, `alphabets.base16.in.16`, `alphabets.base16.in.17`, `alphabets.base16.in.18`, `alphabets.base16.in.19`, `alphabets.base16.in.20`, `alphabets.base16.in.21`, `alphabets.base16.in.22`, `alphabets.base16.last.4`, `alphabets.base16.last.5`, `alphabets.base16.last.6`, `lengths.base16.3`, `lengths.base16.5`, `lengths.base16.7`, `octets.base16.one.11`, `octets.base16.one.12`, `octets.base16.one.13`, `octets.base16.one.14`, `octets.base16.one.15`, `octets.base16.one.16`, `octets.base16.one.27`, `octets.base16.one.28`, `octets.base16.one.29`, `octets.base16.one.30`, `octets.base16.one.31`, `octets.base16.one.32`, `octets.base16.one.43`, `octets.base16.one.44`, `octets.base16.one.45`, `octets.base16.one.46`, `octets.base16.one.47`, `octets.base16.one.48`, `octets.base16.one.59`, `octets.base16.one.60`, `octets.base16.one.61`, `octets.base16.one.62`, `octets.base16.one.63`, `octets.base16.one.64`, `octets.base16.one.75`, `octets.base16.one.76`, `octets.base16.one.77`, `octets.base16.one.78`, `octets.base16.one.79`, `octets.base16.one.80`, `octets.base16.one.91`, `octets.base16.one.92`, `octets.base16.one.93`, `octets.base16.one.94`, `octets.base16.one.95`, `octets.base16.one.96`, `octets.base16.one.107`, `octets.base16.one.108`, `octets.base16.one.109`, `octets.base16.one.110`, `octets.base16.one.111`, `octets.base16.one.112`, `octets.base16.one.123`, `octets.base16.one.124`, `octets.base16.one.125`, `octets.base16.one.126`, `octets.base16.one.127`, `octets.base16.one.128`, `octets.base16.one.139`, `octets.base16.one.140`, `octets.base16.one.141`, `octets.base16.one.142`, `octets.base16.one.143`, `octets.base16.one.144`, `octets.base16.one.155`, `octets.base16.one.156`, `octets.base16.one.157`, `octets.base16.one.158`, `octets.base16.one.159`, `octets.base16.one.160`, `octets.base16.one.161`, `octets.base16.one.162`, `octets.base16.one.163`, `octets.base16.one.164`, `octets.base16.one.165`, `octets.base16.one.166`, `octets.base16.one.167`, `octets.base16.one.168`, `octets.base16.one.169`, `octets.base16.one.170`, `octets.base16.one.171`, `octets.base16.one.172`, `octets.base16.one.173`, `octets.base16.one.174`, `octets.base16.one.175`, `octets.base16.one.176`, `octets.base16.one.177`, `octets.base16.one.178`, `octets.base16.one.179`, `octets.base16.one.180`, `octets.base16.one.181`, `octets.base16.one.182`, `octets.base16.one.183`, `octets.base16.one.184`, `octets.base16.one.185`, `octets.base16.one.186`, `octets.base16.one.187`, `octets.base16.one.188`, `octets.base16.one.189`, `octets.base16.one.190`, `octets.base16.one.191`, `octets.base16.one.192`, `octets.base16.one.193`, `octets.base16.one.194`, `octets.base16.one.195`, `octets.base16.one.196`, `octets.base16.one.197`, `octets.base16.one.198`, `octets.base16.one.199`, `octets.base16.one.200`, `octets.base16.one.201`, `octets.base16.one.202`, `octets.base16.one.203`, `octets.base16.one.204`, `octets.base16.one.205`, `octets.base16.one.206`, `octets.base16.one.207`, `octets.base16.one.208`, `octets.base16.one.209`, `octets.base16.one.210`, `octets.base16.one.211`, `octets.base16.one.212`, `octets.base16.one.213`, `octets.base16.one.214`, `octets.base16.one.215`, `octets.base16.one.216`, `octets.base16.one.217`, `octets.base16.one.218`, `octets.base16.one.219`, `octets.base16.one.220`, `octets.base16.one.221`, `octets.base16.one.222`, `octets.base16.one.223`, `octets.base16.one.224`, `octets.base16.one.225`, `octets.base16.one.226`, `octets.base16.one.227`, `octets.base16.one.228`, `octets.base16.one.229`, `octets.base16.one.230`, `octets.base16.one.231`, `octets.base16.one.232`, `octets.base16.one.233`, `octets.base16.one.234`, `octets.base16.one.235`, `octets.base16.one.236`, `octets.base16.one.237`, `octets.base16.one.238`, `octets.base16.one.239`, `octets.base16.one.240`, `octets.base16.one.241`, `octets.base16.one.242`, `octets.base16.one.243`, `octets.base16.one.244`, `octets.base16.one.245`, `octets.base16.one.246`, `octets.base16.one.247`, `octets.base16.one.248`, `octets.base16.one.249`, `octets.base16.one.250`, `octets.base16.one.251`, `octets.base16.one.252`, `octets.base16.one.253`, `octets.base16.one.254`, `octets.base16.one.255`, `octets.base16.one.256`, `octets.base16.length.2`, `octets.base16.length.3`, `octets.base16.length.5`, `octets.base16.length.6`, `octets.base16.length.7`, `octets.base16.length.8`, `octets.base16.length.9`, `octets.base16.length.10`, `octets.base16.length.11`, `octets.base16.length.12`, `octets.base16.length.13`, `octets.base16.length.14`, `octets.base16.length.15`, `octets.base16.length.16`, `octets.base16.length.17`, `octets.base16.length.18`, `octets.base16.length.19`, `octets.base16.length.20`, `octets.base16.length.21`, `octets.base16.run.2`, `octets.base16.upper.2`, `octets.base16.run.3`, `octets.base16.upper.3`, `octets.base16.run.4`, `octets.base16.upper.4`, `octets.base16.mixed.1`, `octets.base16.mixed.2`, `octets.base16.mixed.3`, `octets.base16.mixed.4`, `options.base16.12`, `options.base16.14`, `options.base16.17`, `options.base16.18`, `options.base16.19`, `options.base16.24`, `options.base16.25`, `options.base16.27`, `options.base16.28`, `options.base16.29`, `options.base16.33`, `options.base16.34`, `options.base16.35`, `options.base16.38`, `options.base16.39`, `module-tables.base16.8`, `sampled.base16.9`, `sampled.base16.11`, `sampled.base16.12`, `sampled.base16.18`, `sampled.base16.19`, `sampled.base16.32`, `sampled.base16.34`, `sampled.base16.36`, `sampled.base16.40`, `sampled.base16.41`, `sampled.base16.42`, `sampled.base16.43`, `sampled.base16.45`, `sampled.base16.51`, `sampled.base16.52`, `sampled.base16.56`, `sampled.base16.57`, `sampled.base16.59`, `sampled.base16.62`, `sampled.base16.66`, `sampled.base16.76`, `sampled.base16.89`, `sampled.base16.94`, `sampled.base16.98`, `sampled.base16.99`, `sampled.base16.103`, `sampled.base16.107`, `sampled.base16.111`, `sampled.base16.118`, `sampled.base16.119`, `sampled.base16.127`, `sampled.base16.128`, `sampled.base16.131`, `sampled.base16.132`, `sampled.base16.139`, `sampled.base16.142`, `sampled.base16.145`, `choice-length-limit.base16.malformed.3`, `choice-length-limit.base16.bounds.2`, `choice-length-limit.base16.bounds.3`, `choice-missing-padding.base16.off.2` |
| Bits beyond the last octet in a final character need not be zero, where RFC 4648 section 3.5 lets a decoder refuse them | this README, The formats; `choice-trailing-bits` holds the rest | `padding.base64.last.9`, `padding.base64.after.9`, `padding.base64.last.10`, `padding.base64.after.10`, `padding.base64url.last.9`, `padding.base64url.after.9`, `padding.base64url.last.10`, `padding.base64url.after.10`, `padding.base32.run.2`, `padding.base32.run-after.2`, `padding.base32.run.5`, `padding.base32.run-after.5`, `padding.base32.run.7`, `padding.base32.run-after.7`, `padding.base32.runs.3`, `padding.base32.runs.14`, `padding.base32.runs.17`, `module-tables.base64.20`, `module-tables.base64.21`, `module-tables.base32.13`, `sampled.base64.22`, `sampled.base64.24`, `sampled.base64.30`, `sampled.base64.33`, `sampled.base64.61`, `sampled.base64.69`, `sampled.base64.73`, `sampled.base64.82`, `sampled.base64.117`, `sampled.base64.121`, `sampled.base64.129`, `sampled.base64.132`, `sampled.base64url.16`, `sampled.base64url.35`, `sampled.base64url.61`, `sampled.base64url.73`, `sampled.base64url.91`, `sampled.base64url.94`, `sampled.base64url.104`, `sampled.base64url.122`, `sampled.base64url.132`, `sampled.base64url.140`, `sampled.base64url.149`, `sampled.base64url.150`, `sampled.base32.53`, `sampled.base32.60`, `missing-padding.base64.last.23`, `missing-padding.base64.last.25`, `missing-padding.base64.last.48`, `missing-padding.base64.last.50`, `missing-padding.base64.last.73`, `missing-padding.base64.last.75`, `missing-padding.base64.last.98`, `missing-padding.base64.last.100`, `missing-padding.base64.last.123`, `missing-padding.base64.last.125`, `missing-padding.base64url.last.23`, `missing-padding.base64url.last.25`, `missing-padding.base64url.last.48`, `missing-padding.base64url.last.50`, `missing-padding.base64url.last.73`, `missing-padding.base64url.last.75`, `missing-padding.base64url.last.98`, `missing-padding.base64url.last.100`, `missing-padding.base64url.last.123`, `missing-padding.base64url.last.125`, `choice-missing-padding.base64.last.21`, `choice-missing-padding.base64.last.22`, `choice-missing-padding.base64.last.23`, `choice-missing-padding.base64.last.24`, `choice-missing-padding.base64.last.25`, `choice-missing-padding.base64.last.46`, `choice-missing-padding.base64.last.47`, `choice-missing-padding.base64.last.48`, `choice-missing-padding.base64.last.49`, `choice-missing-padding.base64.last.50`, `choice-missing-padding.base64.last.71`, `choice-missing-padding.base64.last.72`, `choice-missing-padding.base64.last.73`, `choice-missing-padding.base64.last.74`, `choice-missing-padding.base64.last.75`, `choice-missing-padding.base64.last.96`, `choice-missing-padding.base64.last.97`, `choice-missing-padding.base64.last.98`, `choice-missing-padding.base64.last.99`, `choice-missing-padding.base64.last.100`, `choice-missing-padding.base64.last.121`, `choice-missing-padding.base64.last.122`, `choice-missing-padding.base64.last.123`, `choice-missing-padding.base64.last.124`, `choice-missing-padding.base64.last.125`, `choice-missing-padding.base64.within.1`, `choice-missing-padding.base64.within.13`, `choice-missing-padding.base64.within.17`, `choice-missing-padding.base64.within.34`, `choice-missing-padding.base64.within.35`, `choice-missing-padding.base64.issue.10`, `choice-missing-padding.base64url.last.21`, `choice-missing-padding.base64url.last.22`, `choice-missing-padding.base64url.last.23`, `choice-missing-padding.base64url.last.24`, `choice-missing-padding.base64url.last.25`, `choice-missing-padding.base64url.last.46`, `choice-missing-padding.base64url.last.47`, `choice-missing-padding.base64url.last.48`, `choice-missing-padding.base64url.last.49`, `choice-missing-padding.base64url.last.50`, `choice-missing-padding.base64url.last.71`, `choice-missing-padding.base64url.last.72`, `choice-missing-padding.base64url.last.73`, `choice-missing-padding.base64url.last.74`, `choice-missing-padding.base64url.last.75`, `choice-missing-padding.base64url.last.96`, `choice-missing-padding.base64url.last.97`, `choice-missing-padding.base64url.last.98`, `choice-missing-padding.base64url.last.99`, `choice-missing-padding.base64url.last.100`, `choice-missing-padding.base64url.last.121`, `choice-missing-padding.base64url.last.122`, `choice-missing-padding.base64url.last.123`, `choice-missing-padding.base64url.last.124`, `choice-missing-padding.base64url.last.125`, `choice-missing-padding.base64url.within.1`, `choice-missing-padding.base64url.within.13`, `choice-missing-padding.base64url.within.17`, `choice-missing-padding.base64url.within.34`, `choice-missing-padding.base64url.within.35`, `choice-missing-padding.base64url.issue.10` |
| Under `allow_missing_padding` what the option does not admit stays refused: a last quantum of one character, with or without `=`; more `=` than complete the quantum; a `=` that begins a quantum or follows its first character; a character after the padding; the alphabets, as with it off; and bits beyond the last octet are read as with it off. The row marks every case answered by an item the point lists: each refused for `LENGTH`, `PADDING` or `TRAILING`, each accepted with bits beyond the last octet set, and each whose answer differs where the other alphabet's two characters are read as this one's | ltr8-io/ltr8-bytes#55, point 2, proposed | `choice-missing-padding.base64.last.2`, `choice-missing-padding.base64.last.3`, `choice-missing-padding.base64.last.4`, `choice-missing-padding.base64.last.5`, `choice-missing-padding.base64.last.6`, `choice-missing-padding.base64.last.7`, `choice-missing-padding.base64.last.8`, `choice-missing-padding.base64.last.12`, `choice-missing-padding.base64.last.15`, `choice-missing-padding.base64.last.16`, `choice-missing-padding.base64.last.18`, `choice-missing-padding.base64.last.19`, `choice-missing-padding.base64.last.20`, `choice-missing-padding.base64.last.21`, `choice-missing-padding.base64.last.22`, `choice-missing-padding.base64.last.23`, `choice-missing-padding.base64.last.24`, `choice-missing-padding.base64.last.25`, `choice-missing-padding.base64.last.27`, `choice-missing-padding.base64.last.28`, `choice-missing-padding.base64.last.29`, `choice-missing-padding.base64.last.30`, `choice-missing-padding.base64.last.31`, `choice-missing-padding.base64.last.32`, `choice-missing-padding.base64.last.33`, `choice-missing-padding.base64.last.37`, `choice-missing-padding.base64.last.40`, `choice-missing-padding.base64.last.41`, `choice-missing-padding.base64.last.43`, `choice-missing-padding.base64.last.44`, `choice-missing-padding.base64.last.45`, `choice-missing-padding.base64.last.46`, `choice-missing-padding.base64.last.47`, `choice-missing-padding.base64.last.48`, `choice-missing-padding.base64.last.49`, `choice-missing-padding.base64.last.50`, `choice-missing-padding.base64.last.52`, `choice-missing-padding.base64.last.53`, `choice-missing-padding.base64.last.54`, `choice-missing-padding.base64.last.55`, `choice-missing-padding.base64.last.56`, `choice-missing-padding.base64.last.57`, `choice-missing-padding.base64.last.58`, `choice-missing-padding.base64.last.62`, `choice-missing-padding.base64.last.65`, `choice-missing-padding.base64.last.66`, `choice-missing-padding.base64.last.68`, `choice-missing-padding.base64.last.69`, `choice-missing-padding.base64.last.70`, `choice-missing-padding.base64.last.71`, `choice-missing-padding.base64.last.72`, `choice-missing-padding.base64.last.73`, `choice-missing-padding.base64.last.74`, `choice-missing-padding.base64.last.75`, `choice-missing-padding.base64.last.77`, `choice-missing-padding.base64.last.78`, `choice-missing-padding.base64.last.79`, `choice-missing-padding.base64.last.80`, `choice-missing-padding.base64.last.81`, `choice-missing-padding.base64.last.82`, `choice-missing-padding.base64.last.83`, `choice-missing-padding.base64.last.87`, `choice-missing-padding.base64.last.90`, `choice-missing-padding.base64.last.91`, `choice-missing-padding.base64.last.93`, `choice-missing-padding.base64.last.94`, `choice-missing-padding.base64.last.95`, `choice-missing-padding.base64.last.96`, `choice-missing-padding.base64.last.97`, `choice-missing-padding.base64.last.98`, `choice-missing-padding.base64.last.99`, `choice-missing-padding.base64.last.100`, `choice-missing-padding.base64.last.102`, `choice-missing-padding.base64.last.103`, `choice-missing-padding.base64.last.104`, `choice-missing-padding.base64.last.105`, `choice-missing-padding.base64.last.106`, `choice-missing-padding.base64.last.107`, `choice-missing-padding.base64.last.108`, `choice-missing-padding.base64.last.112`, `choice-missing-padding.base64.last.115`, `choice-missing-padding.base64.last.116`, `choice-missing-padding.base64.last.118`, `choice-missing-padding.base64.last.119`, `choice-missing-padding.base64.last.120`, `choice-missing-padding.base64.last.121`, `choice-missing-padding.base64.last.122`, `choice-missing-padding.base64.last.123`, `choice-missing-padding.base64.last.124`, `choice-missing-padding.base64.last.125`, `choice-missing-padding.base64.runs.1`, `choice-missing-padding.base64.runs.2`, `choice-missing-padding.base64.runs.3`, `choice-missing-padding.base64.runs.4`, `choice-missing-padding.base64.runs.5`, `choice-missing-padding.base64.runs.6`, `choice-missing-padding.base64.runs.7`, `choice-missing-padding.base64.runs.8`, `choice-missing-padding.base64.runs.9`, `choice-missing-padding.base64.runs.10`, `choice-missing-padding.base64.runs.11`, `choice-missing-padding.base64.runs.12`, `choice-missing-padding.base64.runs.13`, `choice-missing-padding.base64.runs.14`, `choice-missing-padding.base64.runs.15`, `choice-missing-padding.base64.within.1`, `choice-missing-padding.base64.within.5`, `choice-missing-padding.base64.within.6`, `choice-missing-padding.base64.within.7`, `choice-missing-padding.base64.within.8`, `choice-missing-padding.base64.within.9`, `choice-missing-padding.base64.within.10`, `choice-missing-padding.base64.within.11`, `choice-missing-padding.base64.within.12`, `choice-missing-padding.base64.within.13`, `choice-missing-padding.base64.within.15`, `choice-missing-padding.base64.within.16`, `choice-missing-padding.base64.within.17`, `choice-missing-padding.base64.within.19`, `choice-missing-padding.base64.within.20`, `choice-missing-padding.base64.within.21`, `choice-missing-padding.base64.within.22`, `choice-missing-padding.base64.within.23`, `choice-missing-padding.base64.within.25`, `choice-missing-padding.base64.within.26`, `choice-missing-padding.base64.within.27`, `choice-missing-padding.base64.within.28`, `choice-missing-padding.base64.within.29`, `choice-missing-padding.base64.within.30`, `choice-missing-padding.base64.within.32`, `choice-missing-padding.base64.within.33`, `choice-missing-padding.base64.within.34`, `choice-missing-padding.base64.within.35`, `choice-missing-padding.base64.within.37`, `choice-missing-padding.base64.within.38`, `choice-missing-padding.base64.within.39`, `choice-missing-padding.base64.within.40`, `choice-missing-padding.base64.within.41`, `choice-missing-padding.base64.within.42`, `choice-missing-padding.base64.within.43`, `choice-missing-padding.base64.within.44`, `choice-missing-padding.base64.within.45`, `choice-missing-padding.base64.within.46`, `choice-missing-padding.base64.within.47`, `choice-missing-padding.base64.within.48`, `choice-missing-padding.base64.character.22`, `choice-missing-padding.base64.character.37`, `choice-missing-padding.base64.character.38`, `choice-missing-padding.base64.character.39`, `choice-missing-padding.base64.character.40`, `choice-missing-padding.base64.character.41`, `choice-missing-padding.base64.other.1`, `choice-missing-padding.base64.other.2`, `choice-missing-padding.base64.other.3`, `choice-missing-padding.base64.other.4`, `choice-missing-padding.base64.other.5`, `choice-missing-padding.base64.other.6`, `choice-missing-padding.base64.other.16`, `choice-missing-padding.base64.other.17`, `choice-missing-padding.base64.other.18`, `choice-missing-padding.base64.other.19`, `choice-missing-padding.base64.other.20`, `choice-missing-padding.base64.other.21`, `choice-missing-padding.base64.other.22`, `choice-missing-padding.base64.other.23`, `choice-missing-padding.base64.other.27`, `choice-missing-padding.base64.other.31`, `choice-missing-padding.base64.other.35`, `choice-missing-padding.base64.long.4`, `choice-missing-padding.base64.long.5`, `choice-missing-padding.base64.long.11`, `choice-missing-padding.base64.long.12`, `choice-missing-padding.base64.long.14`, `choice-missing-padding.base64.long.18`, `choice-missing-padding.base64.long.19`, `choice-missing-padding.base64.long.21`, `choice-missing-padding.base64.long.25`, `choice-missing-padding.base64.long.26`, `choice-missing-padding.base64.long.32`, `choice-missing-padding.base64.long.33`, `choice-missing-padding.base64.long.35`, `choice-missing-padding.base64.long.39`, `choice-missing-padding.base64.long.40`, `choice-missing-padding.base64.long.42`, `choice-missing-padding.base64.long.46`, `choice-missing-padding.base64.long.47`, `choice-missing-padding.base64.long.53`, `choice-missing-padding.base64.long.54`, `choice-missing-padding.base64.long.56`, `choice-missing-padding.base64.long.60`, `choice-missing-padding.base64.long.61`, `choice-missing-padding.base64.long.63`, `choice-missing-padding.base64.long.67`, `choice-missing-padding.base64.long.68`, `choice-missing-padding.base64.long.74`, `choice-missing-padding.base64.long.75`, `choice-missing-padding.base64.long.77`, `choice-missing-padding.base64.long.81`, `choice-missing-padding.base64.long.82`, `choice-missing-padding.base64.long.84`, `choice-missing-padding.base64.sized.25`, `choice-missing-padding.base64.sized.28`, `choice-missing-padding.base64.sized.29`, `choice-missing-padding.base64.sized.32`, `choice-missing-padding.base64.sized.34`, `choice-missing-padding.base64.sized.37`, `choice-missing-padding.base64.sized.39`, `choice-missing-padding.base64.sized.42`, `choice-missing-padding.base64.sized.49`, `choice-missing-padding.base64.sized.52`, `choice-missing-padding.base64.issue.4`, `choice-missing-padding.base64.issue.5`, `choice-missing-padding.base64.issue.6`, `choice-missing-padding.base64.issue.7`, `choice-missing-padding.base64.issue.8`, `choice-missing-padding.base64.issue.10`, `choice-missing-padding.base64.rfc.1`, `choice-missing-padding.base64.rfc.5`, `choice-missing-padding.base64.octets.5`, `choice-missing-padding.base64.octets.8`, `choice-missing-padding.base64.octets.10`, `choice-missing-padding.base64.octets.11`, `choice-missing-padding.base64.octets.13`, `choice-missing-padding.base64.octets.14`, `choice-missing-padding.base64url.last.2`, `choice-missing-padding.base64url.last.3`, `choice-missing-padding.base64url.last.4`, `choice-missing-padding.base64url.last.5`, `choice-missing-padding.base64url.last.6`, `choice-missing-padding.base64url.last.7`, `choice-missing-padding.base64url.last.8`, `choice-missing-padding.base64url.last.12`, `choice-missing-padding.base64url.last.15`, `choice-missing-padding.base64url.last.16`, `choice-missing-padding.base64url.last.18`, `choice-missing-padding.base64url.last.19`, `choice-missing-padding.base64url.last.20`, `choice-missing-padding.base64url.last.21`, `choice-missing-padding.base64url.last.22`, `choice-missing-padding.base64url.last.23`, `choice-missing-padding.base64url.last.24`, `choice-missing-padding.base64url.last.25`, `choice-missing-padding.base64url.last.27`, `choice-missing-padding.base64url.last.28`, `choice-missing-padding.base64url.last.29`, `choice-missing-padding.base64url.last.30`, `choice-missing-padding.base64url.last.31`, `choice-missing-padding.base64url.last.32`, `choice-missing-padding.base64url.last.33`, `choice-missing-padding.base64url.last.37`, `choice-missing-padding.base64url.last.40`, `choice-missing-padding.base64url.last.41`, `choice-missing-padding.base64url.last.43`, `choice-missing-padding.base64url.last.44`, `choice-missing-padding.base64url.last.45`, `choice-missing-padding.base64url.last.46`, `choice-missing-padding.base64url.last.47`, `choice-missing-padding.base64url.last.48`, `choice-missing-padding.base64url.last.49`, `choice-missing-padding.base64url.last.50`, `choice-missing-padding.base64url.last.52`, `choice-missing-padding.base64url.last.53`, `choice-missing-padding.base64url.last.54`, `choice-missing-padding.base64url.last.55`, `choice-missing-padding.base64url.last.56`, `choice-missing-padding.base64url.last.57`, `choice-missing-padding.base64url.last.58`, `choice-missing-padding.base64url.last.62`, `choice-missing-padding.base64url.last.65`, `choice-missing-padding.base64url.last.66`, `choice-missing-padding.base64url.last.68`, `choice-missing-padding.base64url.last.69`, `choice-missing-padding.base64url.last.70`, `choice-missing-padding.base64url.last.71`, `choice-missing-padding.base64url.last.72`, `choice-missing-padding.base64url.last.73`, `choice-missing-padding.base64url.last.74`, `choice-missing-padding.base64url.last.75`, `choice-missing-padding.base64url.last.77`, `choice-missing-padding.base64url.last.78`, `choice-missing-padding.base64url.last.79`, `choice-missing-padding.base64url.last.80`, `choice-missing-padding.base64url.last.81`, `choice-missing-padding.base64url.last.82`, `choice-missing-padding.base64url.last.83`, `choice-missing-padding.base64url.last.87`, `choice-missing-padding.base64url.last.90`, `choice-missing-padding.base64url.last.91`, `choice-missing-padding.base64url.last.93`, `choice-missing-padding.base64url.last.94`, `choice-missing-padding.base64url.last.95`, `choice-missing-padding.base64url.last.96`, `choice-missing-padding.base64url.last.97`, `choice-missing-padding.base64url.last.98`, `choice-missing-padding.base64url.last.99`, `choice-missing-padding.base64url.last.100`, `choice-missing-padding.base64url.last.102`, `choice-missing-padding.base64url.last.103`, `choice-missing-padding.base64url.last.104`, `choice-missing-padding.base64url.last.105`, `choice-missing-padding.base64url.last.106`, `choice-missing-padding.base64url.last.107`, `choice-missing-padding.base64url.last.108`, `choice-missing-padding.base64url.last.112`, `choice-missing-padding.base64url.last.115`, `choice-missing-padding.base64url.last.116`, `choice-missing-padding.base64url.last.118`, `choice-missing-padding.base64url.last.119`, `choice-missing-padding.base64url.last.120`, `choice-missing-padding.base64url.last.121`, `choice-missing-padding.base64url.last.122`, `choice-missing-padding.base64url.last.123`, `choice-missing-padding.base64url.last.124`, `choice-missing-padding.base64url.last.125`, `choice-missing-padding.base64url.runs.1`, `choice-missing-padding.base64url.runs.2`, `choice-missing-padding.base64url.runs.3`, `choice-missing-padding.base64url.runs.4`, `choice-missing-padding.base64url.runs.5`, `choice-missing-padding.base64url.runs.6`, `choice-missing-padding.base64url.runs.7`, `choice-missing-padding.base64url.runs.8`, `choice-missing-padding.base64url.runs.9`, `choice-missing-padding.base64url.runs.10`, `choice-missing-padding.base64url.runs.11`, `choice-missing-padding.base64url.runs.12`, `choice-missing-padding.base64url.runs.13`, `choice-missing-padding.base64url.runs.14`, `choice-missing-padding.base64url.runs.15`, `choice-missing-padding.base64url.within.1`, `choice-missing-padding.base64url.within.5`, `choice-missing-padding.base64url.within.6`, `choice-missing-padding.base64url.within.7`, `choice-missing-padding.base64url.within.8`, `choice-missing-padding.base64url.within.9`, `choice-missing-padding.base64url.within.10`, `choice-missing-padding.base64url.within.11`, `choice-missing-padding.base64url.within.12`, `choice-missing-padding.base64url.within.13`, `choice-missing-padding.base64url.within.15`, `choice-missing-padding.base64url.within.16`, `choice-missing-padding.base64url.within.17`, `choice-missing-padding.base64url.within.19`, `choice-missing-padding.base64url.within.20`, `choice-missing-padding.base64url.within.21`, `choice-missing-padding.base64url.within.22`, `choice-missing-padding.base64url.within.23`, `choice-missing-padding.base64url.within.25`, `choice-missing-padding.base64url.within.26`, `choice-missing-padding.base64url.within.27`, `choice-missing-padding.base64url.within.28`, `choice-missing-padding.base64url.within.29`, `choice-missing-padding.base64url.within.30`, `choice-missing-padding.base64url.within.32`, `choice-missing-padding.base64url.within.33`, `choice-missing-padding.base64url.within.34`, `choice-missing-padding.base64url.within.35`, `choice-missing-padding.base64url.within.37`, `choice-missing-padding.base64url.within.38`, `choice-missing-padding.base64url.within.39`, `choice-missing-padding.base64url.within.40`, `choice-missing-padding.base64url.within.41`, `choice-missing-padding.base64url.within.42`, `choice-missing-padding.base64url.within.43`, `choice-missing-padding.base64url.within.44`, `choice-missing-padding.base64url.within.45`, `choice-missing-padding.base64url.within.46`, `choice-missing-padding.base64url.within.47`, `choice-missing-padding.base64url.within.48`, `choice-missing-padding.base64url.character.22`, `choice-missing-padding.base64url.character.37`, `choice-missing-padding.base64url.character.38`, `choice-missing-padding.base64url.character.39`, `choice-missing-padding.base64url.character.40`, `choice-missing-padding.base64url.character.41`, `choice-missing-padding.base64url.other.1`, `choice-missing-padding.base64url.other.2`, `choice-missing-padding.base64url.other.3`, `choice-missing-padding.base64url.other.4`, `choice-missing-padding.base64url.other.5`, `choice-missing-padding.base64url.other.6`, `choice-missing-padding.base64url.other.16`, `choice-missing-padding.base64url.other.17`, `choice-missing-padding.base64url.other.18`, `choice-missing-padding.base64url.other.19`, `choice-missing-padding.base64url.other.20`, `choice-missing-padding.base64url.other.21`, `choice-missing-padding.base64url.other.22`, `choice-missing-padding.base64url.other.23`, `choice-missing-padding.base64url.other.27`, `choice-missing-padding.base64url.other.31`, `choice-missing-padding.base64url.other.35`, `choice-missing-padding.base64url.long.4`, `choice-missing-padding.base64url.long.5`, `choice-missing-padding.base64url.long.11`, `choice-missing-padding.base64url.long.12`, `choice-missing-padding.base64url.long.14`, `choice-missing-padding.base64url.long.18`, `choice-missing-padding.base64url.long.19`, `choice-missing-padding.base64url.long.21`, `choice-missing-padding.base64url.long.25`, `choice-missing-padding.base64url.long.26`, `choice-missing-padding.base64url.long.32`, `choice-missing-padding.base64url.long.33`, `choice-missing-padding.base64url.long.35`, `choice-missing-padding.base64url.long.39`, `choice-missing-padding.base64url.long.40`, `choice-missing-padding.base64url.long.42`, `choice-missing-padding.base64url.long.46`, `choice-missing-padding.base64url.long.47`, `choice-missing-padding.base64url.long.53`, `choice-missing-padding.base64url.long.54`, `choice-missing-padding.base64url.long.56`, `choice-missing-padding.base64url.long.60`, `choice-missing-padding.base64url.long.61`, `choice-missing-padding.base64url.long.63`, `choice-missing-padding.base64url.long.67`, `choice-missing-padding.base64url.long.68`, `choice-missing-padding.base64url.long.74`, `choice-missing-padding.base64url.long.75`, `choice-missing-padding.base64url.long.77`, `choice-missing-padding.base64url.long.81`, `choice-missing-padding.base64url.long.82`, `choice-missing-padding.base64url.long.84`, `choice-missing-padding.base64url.sized.25`, `choice-missing-padding.base64url.sized.28`, `choice-missing-padding.base64url.sized.29`, `choice-missing-padding.base64url.sized.32`, `choice-missing-padding.base64url.sized.34`, `choice-missing-padding.base64url.sized.37`, `choice-missing-padding.base64url.sized.39`, `choice-missing-padding.base64url.sized.42`, `choice-missing-padding.base64url.sized.49`, `choice-missing-padding.base64url.sized.52`, `choice-missing-padding.base64url.issue.4`, `choice-missing-padding.base64url.issue.5`, `choice-missing-padding.base64url.issue.6`, `choice-missing-padding.base64url.issue.7`, `choice-missing-padding.base64url.issue.8`, `choice-missing-padding.base64url.issue.10`, `choice-missing-padding.base64url.rfc.2`, `choice-missing-padding.base64url.octets.5`, `choice-missing-padding.base64url.octets.8`, `choice-missing-padding.base64url.octets.10`, `choice-missing-padding.base64url.octets.11`, `choice-missing-padding.base64url.octets.13`, `choice-missing-padding.base64url.octets.14` |
| No reason is added. Under `allow_missing_padding`, `LENGTH` refuses a text whose last quantum is one character with no `=`, and names no position; `PADDING` and `TRAILING` are given where they are with it off. With it off, a text the option admits is refused for `LENGTH` with no index, where the family's rule asks of an option that changes what the grammar reads a syntax refusal with a reason and an index. The row marks every case answered by an item the point lists: each refused with the option set for one of those three reasons, and each refused for `LENGTH` without it whose text the option admits. Were every refusal of base64 and base64url for `LENGTH` given an index, 846 cases more would change, each found by its reason | ltr8-io/ltr8-bytes#55, point 3, proposed; the absent index awaits a ruling | `lengths.base64.3`, `lengths.base64.4`, `lengths.base64.7`, `lengths.base64.8`, `lengths.base64.11`, `lengths.base64.12`, `lengths.base64url.3`, `lengths.base64url.4`, `lengths.base64url.7`, `lengths.base64url.8`, `lengths.base64url.11`, `lengths.base64url.12`, `options.base64.form-next.4`, `options.base64.form-next.5`, `options.base64.form-next.6`, `module-tables.base64.1`, `module-tables.base64url.1`, `sampled.base64.3`, `sampled.base64.19`, `sampled.base64.72`, `sampled.base64.89`, `sampled.base64.94`, `sampled.base64.110`, `sampled.base64.134`, `sampled.base64url.14`, `sampled.base64url.51`, `sampled.base64url.62`, `sampled.base64url.77`, `sampled.base64url.82`, `sampled.base64url.96`, `sampled.base64url.97`, `sampled.base64url.101`, `sampled.base64url.110`, `missing-padding.base64.last.9`, `missing-padding.base64.last.10`, `missing-padding.base64.last.13`, `missing-padding.base64.last.21`, `missing-padding.base64.last.22`, `missing-padding.base64.last.24`, `missing-padding.base64.last.34`, `missing-padding.base64.last.35`, `missing-padding.base64.last.38`, `missing-padding.base64.last.46`, `missing-padding.base64.last.47`, `missing-padding.base64.last.49`, `missing-padding.base64.last.59`, `missing-padding.base64.last.60`, `missing-padding.base64.last.63`, `missing-padding.base64.last.71`, `missing-padding.base64.last.72`, `missing-padding.base64.last.74`, `missing-padding.base64.last.84`, `missing-padding.base64.last.85`, `missing-padding.base64.last.88`, `missing-padding.base64.last.96`, `missing-padding.base64.last.97`, `missing-padding.base64.last.99`, `missing-padding.base64.last.109`, `missing-padding.base64.last.110`, `missing-padding.base64.last.113`, `missing-padding.base64.last.121`, `missing-padding.base64.last.122`, `missing-padding.base64.last.124`, `missing-padding.base64.within.1`, `missing-padding.base64.within.2`, `missing-padding.base64.within.13`, `missing-padding.base64.within.17`, `missing-padding.base64.within.18`, `missing-padding.base64.within.34`, `missing-padding.base64.within.35`, `missing-padding.base64.long.1`, `missing-padding.base64.long.8`, `missing-padding.base64.long.15`, `missing-padding.base64.long.22`, `missing-padding.base64.long.29`, `missing-padding.base64.long.36`, `missing-padding.base64.long.43`, `missing-padding.base64.long.50`, `missing-padding.base64.long.57`, `missing-padding.base64.long.64`, `missing-padding.base64.long.71`, `missing-padding.base64.long.78`, `missing-padding.base64.sized.5`, `missing-padding.base64.sized.8`, `missing-padding.base64.sized.10`, `missing-padding.base64.sized.13`, `missing-padding.base64.sized.15`, `missing-padding.base64.sized.18`, `missing-padding.base64.sized.20`, `missing-padding.base64.sized.23`, `missing-padding.base64.sized.54`, `missing-padding.base64.sized.57`, `missing-padding.base64.sized.59`, `missing-padding.base64.sized.62`, `missing-padding.base64.issue.1`, `missing-padding.base64.issue.2`, `missing-padding.base64.issue.3`, `missing-padding.base64.issue.9`, `missing-padding.base64.issue.10`, `missing-padding.base64.rfc.2`, `missing-padding.base64.rfc.4`, `missing-padding.base64.rfc.7`, `missing-padding.base64url.last.9`, `missing-padding.base64url.last.10`, `missing-padding.base64url.last.13`, `missing-padding.base64url.last.21`, `missing-padding.base64url.last.22`, `missing-padding.base64url.last.24`, `missing-padding.base64url.last.34`, `missing-padding.base64url.last.35`, `missing-padding.base64url.last.38`, `missing-padding.base64url.last.46`, `missing-padding.base64url.last.47`, `missing-padding.base64url.last.49`, `missing-padding.base64url.last.59`, `missing-padding.base64url.last.60`, `missing-padding.base64url.last.63`, `missing-padding.base64url.last.71`, `missing-padding.base64url.last.72`, `missing-padding.base64url.last.74`, `missing-padding.base64url.last.84`, `missing-padding.base64url.last.85`, `missing-padding.base64url.last.88`, `missing-padding.base64url.last.96`, `missing-padding.base64url.last.97`, `missing-padding.base64url.last.99`, `missing-padding.base64url.last.109`, `missing-padding.base64url.last.110`, `missing-padding.base64url.last.113`, `missing-padding.base64url.last.121`, `missing-padding.base64url.last.122`, `missing-padding.base64url.last.124`, `missing-padding.base64url.within.1`, `missing-padding.base64url.within.2`, `missing-padding.base64url.within.13`, `missing-padding.base64url.within.17`, `missing-padding.base64url.within.18`, `missing-padding.base64url.within.34`, `missing-padding.base64url.within.35`, `missing-padding.base64url.long.1`, `missing-padding.base64url.long.8`, `missing-padding.base64url.long.15`, `missing-padding.base64url.long.22`, `missing-padding.base64url.long.29`, `missing-padding.base64url.long.36`, `missing-padding.base64url.long.43`, `missing-padding.base64url.long.50`, `missing-padding.base64url.long.57`, `missing-padding.base64url.long.64`, `missing-padding.base64url.long.71`, `missing-padding.base64url.long.78`, `missing-padding.base64url.sized.5`, `missing-padding.base64url.sized.8`, `missing-padding.base64url.sized.10`, `missing-padding.base64url.sized.13`, `missing-padding.base64url.sized.15`, `missing-padding.base64url.sized.18`, `missing-padding.base64url.sized.20`, `missing-padding.base64url.sized.23`, `missing-padding.base64url.sized.54`, `missing-padding.base64url.sized.57`, `missing-padding.base64url.sized.59`, `missing-padding.base64url.sized.62`, `missing-padding.base64url.issue.1`, `missing-padding.base64url.issue.2`, `missing-padding.base64url.issue.3`, `missing-padding.base64url.issue.9`, `missing-padding.base64url.issue.10`, `missing-padding.base64url.rfc.1`, `missing-padding.base64url.rfc.4`, `missing-padding.base64url.rfc.5`, `missing-padding.base64url.rfc.7`, `choice-missing-padding.base64.last.2`, `choice-missing-padding.base64.last.3`, `choice-missing-padding.base64.last.4`, `choice-missing-padding.base64.last.5`, `choice-missing-padding.base64.last.6`, `choice-missing-padding.base64.last.7`, `choice-missing-padding.base64.last.8`, `choice-missing-padding.base64.last.12`, `choice-missing-padding.base64.last.15`, `choice-missing-padding.base64.last.16`, `choice-missing-padding.base64.last.18`, `choice-missing-padding.base64.last.19`, `choice-missing-padding.base64.last.20`, `choice-missing-padding.base64.last.27`, `choice-missing-padding.base64.last.28`, `choice-missing-padding.base64.last.29`, `choice-missing-padding.base64.last.30`, `choice-missing-padding.base64.last.31`, `choice-missing-padding.base64.last.32`, `choice-missing-padding.base64.last.33`, `choice-missing-padding.base64.last.37`, `choice-missing-padding.base64.last.40`, `choice-missing-padding.base64.last.41`, `choice-missing-padding.base64.last.43`, `choice-missing-padding.base64.last.44`, `choice-missing-padding.base64.last.45`, `choice-missing-padding.base64.last.52`, `choice-missing-padding.base64.last.53`, `choice-missing-padding.base64.last.54`, `choice-missing-padding.base64.last.55`, `choice-missing-padding.base64.last.56`, `choice-missing-padding.base64.last.57`, `choice-missing-padding.base64.last.58`, `choice-missing-padding.base64.last.62`, `choice-missing-padding.base64.last.65`, `choice-missing-padding.base64.last.66`, `choice-missing-padding.base64.last.68`, `choice-missing-padding.base64.last.69`, `choice-missing-padding.base64.last.70`, `choice-missing-padding.base64.last.77`, `choice-missing-padding.base64.last.78`, `choice-missing-padding.base64.last.79`, `choice-missing-padding.base64.last.80`, `choice-missing-padding.base64.last.81`, `choice-missing-padding.base64.last.82`, `choice-missing-padding.base64.last.83`, `choice-missing-padding.base64.last.87`, `choice-missing-padding.base64.last.90`, `choice-missing-padding.base64.last.91`, `choice-missing-padding.base64.last.93`, `choice-missing-padding.base64.last.94`, `choice-missing-padding.base64.last.95`, `choice-missing-padding.base64.last.102`, `choice-missing-padding.base64.last.103`, `choice-missing-padding.base64.last.104`, `choice-missing-padding.base64.last.105`, `choice-missing-padding.base64.last.106`, `choice-missing-padding.base64.last.107`, `choice-missing-padding.base64.last.108`, `choice-missing-padding.base64.last.112`, `choice-missing-padding.base64.last.115`, `choice-missing-padding.base64.last.116`, `choice-missing-padding.base64.last.118`, `choice-missing-padding.base64.last.119`, `choice-missing-padding.base64.last.120`, `choice-missing-padding.base64.runs.1`, `choice-missing-padding.base64.runs.2`, `choice-missing-padding.base64.runs.3`, `choice-missing-padding.base64.runs.4`, `choice-missing-padding.base64.runs.5`, `choice-missing-padding.base64.runs.6`, `choice-missing-padding.base64.runs.7`, `choice-missing-padding.base64.runs.8`, `choice-missing-padding.base64.runs.9`, `choice-missing-padding.base64.runs.10`, `choice-missing-padding.base64.runs.11`, `choice-missing-padding.base64.runs.12`, `choice-missing-padding.base64.runs.13`, `choice-missing-padding.base64.runs.14`, `choice-missing-padding.base64.runs.15`, `choice-missing-padding.base64.within.5`, `choice-missing-padding.base64.within.6`, `choice-missing-padding.base64.within.7`, `choice-missing-padding.base64.within.8`, `choice-missing-padding.base64.within.9`, `choice-missing-padding.base64.within.10`, `choice-missing-padding.base64.within.11`, `choice-missing-padding.base64.within.12`, `choice-missing-padding.base64.within.15`, `choice-missing-padding.base64.within.16`, `choice-missing-padding.base64.within.19`, `choice-missing-padding.base64.within.20`, `choice-missing-padding.base64.within.21`, `choice-missing-padding.base64.within.22`, `choice-missing-padding.base64.within.23`, `choice-missing-padding.base64.within.25`, `choice-missing-padding.base64.within.26`, `choice-missing-padding.base64.within.27`, `choice-missing-padding.base64.within.28`, `choice-missing-padding.base64.within.29`, `choice-missing-padding.base64.within.30`, `choice-missing-padding.base64.within.32`, `choice-missing-padding.base64.within.33`, `choice-missing-padding.base64.within.37`, `choice-missing-padding.base64.within.38`, `choice-missing-padding.base64.within.39`, `choice-missing-padding.base64.within.40`, `choice-missing-padding.base64.within.41`, `choice-missing-padding.base64.within.42`, `choice-missing-padding.base64.within.43`, `choice-missing-padding.base64.within.44`, `choice-missing-padding.base64.within.45`, `choice-missing-padding.base64.within.46`, `choice-missing-padding.base64.within.47`, `choice-missing-padding.base64.within.48`, `choice-missing-padding.base64.character.22`, `choice-missing-padding.base64.character.37`, `choice-missing-padding.base64.character.38`, `choice-missing-padding.base64.character.39`, `choice-missing-padding.base64.character.40`, `choice-missing-padding.base64.character.41`, `choice-missing-padding.base64.other.19`, `choice-missing-padding.base64.other.23`, `choice-missing-padding.base64.other.27`, `choice-missing-padding.base64.other.31`, `choice-missing-padding.base64.other.35`, `choice-missing-padding.base64.long.4`, `choice-missing-padding.base64.long.5`, `choice-missing-padding.base64.long.11`, `choice-missing-padding.base64.long.12`, `choice-missing-padding.base64.long.14`, `choice-missing-padding.base64.long.18`, `choice-missing-padding.base64.long.19`, `choice-missing-padding.base64.long.21`, `choice-missing-padding.base64.long.25`, `choice-missing-padding.base64.long.26`, `choice-missing-padding.base64.long.32`, `choice-missing-padding.base64.long.33`, `choice-missing-padding.base64.long.35`, `choice-missing-padding.base64.long.39`, `choice-missing-padding.base64.long.40`, `choice-missing-padding.base64.long.42`, `choice-missing-padding.base64.long.46`, `choice-missing-padding.base64.long.47`, `choice-missing-padding.base64.long.53`, `choice-missing-padding.base64.long.54`, `choice-missing-padding.base64.long.56`, `choice-missing-padding.base64.long.60`, `choice-missing-padding.base64.long.61`, `choice-missing-padding.base64.long.63`, `choice-missing-padding.base64.long.67`, `choice-missing-padding.base64.long.68`, `choice-missing-padding.base64.long.74`, `choice-missing-padding.base64.long.75`, `choice-missing-padding.base64.long.77`, `choice-missing-padding.base64.long.81`, `choice-missing-padding.base64.long.82`, `choice-missing-padding.base64.long.84`, `choice-missing-padding.base64.sized.25`, `choice-missing-padding.base64.sized.28`, `choice-missing-padding.base64.sized.29`, `choice-missing-padding.base64.sized.32`, `choice-missing-padding.base64.sized.34`, `choice-missing-padding.base64.sized.37`, `choice-missing-padding.base64.sized.39`, `choice-missing-padding.base64.sized.42`, `choice-missing-padding.base64.sized.49`, `choice-missing-padding.base64.sized.52`, `choice-missing-padding.base64.issue.4`, `choice-missing-padding.base64.issue.5`, `choice-missing-padding.base64.issue.6`, `choice-missing-padding.base64.issue.7`, `choice-missing-padding.base64.issue.8`, `choice-missing-padding.base64.octets.5`, `choice-missing-padding.base64.octets.8`, `choice-missing-padding.base64.octets.10`, `choice-missing-padding.base64.octets.11`, `choice-missing-padding.base64.octets.13`, `choice-missing-padding.base64.octets.14`, `choice-missing-padding.base64.off.1`, `choice-missing-padding.base64.off.2`, `choice-missing-padding.base64.off.3`, `choice-missing-padding.base64.off.9`, `choice-missing-padding.base64.off.10`, `choice-missing-padding.base64url.last.2`, `choice-missing-padding.base64url.last.3`, `choice-missing-padding.base64url.last.4`, `choice-missing-padding.base64url.last.5`, `choice-missing-padding.base64url.last.6`, `choice-missing-padding.base64url.last.7`, `choice-missing-padding.base64url.last.8`, `choice-missing-padding.base64url.last.12`, `choice-missing-padding.base64url.last.15`, `choice-missing-padding.base64url.last.16`, `choice-missing-padding.base64url.last.18`, `choice-missing-padding.base64url.last.19`, `choice-missing-padding.base64url.last.20`, `choice-missing-padding.base64url.last.27`, `choice-missing-padding.base64url.last.28`, `choice-missing-padding.base64url.last.29`, `choice-missing-padding.base64url.last.30`, `choice-missing-padding.base64url.last.31`, `choice-missing-padding.base64url.last.32`, `choice-missing-padding.base64url.last.33`, `choice-missing-padding.base64url.last.37`, `choice-missing-padding.base64url.last.40`, `choice-missing-padding.base64url.last.41`, `choice-missing-padding.base64url.last.43`, `choice-missing-padding.base64url.last.44`, `choice-missing-padding.base64url.last.45`, `choice-missing-padding.base64url.last.52`, `choice-missing-padding.base64url.last.53`, `choice-missing-padding.base64url.last.54`, `choice-missing-padding.base64url.last.55`, `choice-missing-padding.base64url.last.56`, `choice-missing-padding.base64url.last.57`, `choice-missing-padding.base64url.last.58`, `choice-missing-padding.base64url.last.62`, `choice-missing-padding.base64url.last.65`, `choice-missing-padding.base64url.last.66`, `choice-missing-padding.base64url.last.68`, `choice-missing-padding.base64url.last.69`, `choice-missing-padding.base64url.last.70`, `choice-missing-padding.base64url.last.77`, `choice-missing-padding.base64url.last.78`, `choice-missing-padding.base64url.last.79`, `choice-missing-padding.base64url.last.80`, `choice-missing-padding.base64url.last.81`, `choice-missing-padding.base64url.last.82`, `choice-missing-padding.base64url.last.83`, `choice-missing-padding.base64url.last.87`, `choice-missing-padding.base64url.last.90`, `choice-missing-padding.base64url.last.91`, `choice-missing-padding.base64url.last.93`, `choice-missing-padding.base64url.last.94`, `choice-missing-padding.base64url.last.95`, `choice-missing-padding.base64url.last.102`, `choice-missing-padding.base64url.last.103`, `choice-missing-padding.base64url.last.104`, `choice-missing-padding.base64url.last.105`, `choice-missing-padding.base64url.last.106`, `choice-missing-padding.base64url.last.107`, `choice-missing-padding.base64url.last.108`, `choice-missing-padding.base64url.last.112`, `choice-missing-padding.base64url.last.115`, `choice-missing-padding.base64url.last.116`, `choice-missing-padding.base64url.last.118`, `choice-missing-padding.base64url.last.119`, `choice-missing-padding.base64url.last.120`, `choice-missing-padding.base64url.runs.1`, `choice-missing-padding.base64url.runs.2`, `choice-missing-padding.base64url.runs.3`, `choice-missing-padding.base64url.runs.4`, `choice-missing-padding.base64url.runs.5`, `choice-missing-padding.base64url.runs.6`, `choice-missing-padding.base64url.runs.7`, `choice-missing-padding.base64url.runs.8`, `choice-missing-padding.base64url.runs.9`, `choice-missing-padding.base64url.runs.10`, `choice-missing-padding.base64url.runs.11`, `choice-missing-padding.base64url.runs.12`, `choice-missing-padding.base64url.runs.13`, `choice-missing-padding.base64url.runs.14`, `choice-missing-padding.base64url.runs.15`, `choice-missing-padding.base64url.within.5`, `choice-missing-padding.base64url.within.6`, `choice-missing-padding.base64url.within.7`, `choice-missing-padding.base64url.within.8`, `choice-missing-padding.base64url.within.9`, `choice-missing-padding.base64url.within.10`, `choice-missing-padding.base64url.within.11`, `choice-missing-padding.base64url.within.12`, `choice-missing-padding.base64url.within.15`, `choice-missing-padding.base64url.within.16`, `choice-missing-padding.base64url.within.19`, `choice-missing-padding.base64url.within.20`, `choice-missing-padding.base64url.within.21`, `choice-missing-padding.base64url.within.22`, `choice-missing-padding.base64url.within.23`, `choice-missing-padding.base64url.within.25`, `choice-missing-padding.base64url.within.26`, `choice-missing-padding.base64url.within.27`, `choice-missing-padding.base64url.within.28`, `choice-missing-padding.base64url.within.29`, `choice-missing-padding.base64url.within.30`, `choice-missing-padding.base64url.within.32`, `choice-missing-padding.base64url.within.33`, `choice-missing-padding.base64url.within.37`, `choice-missing-padding.base64url.within.38`, `choice-missing-padding.base64url.within.39`, `choice-missing-padding.base64url.within.40`, `choice-missing-padding.base64url.within.41`, `choice-missing-padding.base64url.within.42`, `choice-missing-padding.base64url.within.43`, `choice-missing-padding.base64url.within.44`, `choice-missing-padding.base64url.within.45`, `choice-missing-padding.base64url.within.46`, `choice-missing-padding.base64url.within.47`, `choice-missing-padding.base64url.within.48`, `choice-missing-padding.base64url.character.22`, `choice-missing-padding.base64url.character.37`, `choice-missing-padding.base64url.character.38`, `choice-missing-padding.base64url.character.39`, `choice-missing-padding.base64url.character.40`, `choice-missing-padding.base64url.character.41`, `choice-missing-padding.base64url.other.19`, `choice-missing-padding.base64url.other.23`, `choice-missing-padding.base64url.other.27`, `choice-missing-padding.base64url.other.31`, `choice-missing-padding.base64url.other.35`, `choice-missing-padding.base64url.long.4`, `choice-missing-padding.base64url.long.5`, `choice-missing-padding.base64url.long.11`, `choice-missing-padding.base64url.long.12`, `choice-missing-padding.base64url.long.14`, `choice-missing-padding.base64url.long.18`, `choice-missing-padding.base64url.long.19`, `choice-missing-padding.base64url.long.21`, `choice-missing-padding.base64url.long.25`, `choice-missing-padding.base64url.long.26`, `choice-missing-padding.base64url.long.32`, `choice-missing-padding.base64url.long.33`, `choice-missing-padding.base64url.long.35`, `choice-missing-padding.base64url.long.39`, `choice-missing-padding.base64url.long.40`, `choice-missing-padding.base64url.long.42`, `choice-missing-padding.base64url.long.46`, `choice-missing-padding.base64url.long.47`, `choice-missing-padding.base64url.long.53`, `choice-missing-padding.base64url.long.54`, `choice-missing-padding.base64url.long.56`, `choice-missing-padding.base64url.long.60`, `choice-missing-padding.base64url.long.61`, `choice-missing-padding.base64url.long.63`, `choice-missing-padding.base64url.long.67`, `choice-missing-padding.base64url.long.68`, `choice-missing-padding.base64url.long.74`, `choice-missing-padding.base64url.long.75`, `choice-missing-padding.base64url.long.77`, `choice-missing-padding.base64url.long.81`, `choice-missing-padding.base64url.long.82`, `choice-missing-padding.base64url.long.84`, `choice-missing-padding.base64url.sized.25`, `choice-missing-padding.base64url.sized.28`, `choice-missing-padding.base64url.sized.29`, `choice-missing-padding.base64url.sized.32`, `choice-missing-padding.base64url.sized.34`, `choice-missing-padding.base64url.sized.37`, `choice-missing-padding.base64url.sized.39`, `choice-missing-padding.base64url.sized.42`, `choice-missing-padding.base64url.sized.49`, `choice-missing-padding.base64url.sized.52`, `choice-missing-padding.base64url.issue.4`, `choice-missing-padding.base64url.issue.5`, `choice-missing-padding.base64url.issue.6`, `choice-missing-padding.base64url.issue.7`, `choice-missing-padding.base64url.issue.8`, `choice-missing-padding.base64url.octets.5`, `choice-missing-padding.base64url.octets.8`, `choice-missing-padding.base64url.octets.10`, `choice-missing-padding.base64url.octets.11`, `choice-missing-padding.base64url.octets.13`, `choice-missing-padding.base64url.octets.14`, `choice-missing-padding.base64url.off.1`, `choice-missing-padding.base64url.off.2`, `choice-missing-padding.base64url.off.3`, `choice-missing-padding.base64url.off.9`, `choice-missing-padding.base64url.off.10` |
| Under `allow_missing_padding` the length is judged before the characters only where the text is of 4n + 1 characters and does not end in `=`. #55's point 4 and its table conflict: its words, read as judging first the length of the characters before the padding, refuse `TWFuT=` for `LENGTH` where the table refuses it for `PADDING` at 5; read as judging the whole length first, as RFC 7515 appendix C does, they refuse `TQ===` and `TWE==` for `LENGTH` where the table refuses each for `TRAILING` at 4. The suite follows the table: the table contradicts the words at `TWFuT=`, and appendix C's reading of the words contradicts the table at `TQ===` and `TWE==`. The row names every case whose answer differs under any of three other readings: those two, and the length judged after the scan from the left | ltr8-io/ltr8-bytes#55, point 4, proposed; the conflict awaits a ruling | `choice-missing-padding.base64.last.2`, `choice-missing-padding.base64.last.6`, `choice-missing-padding.base64.last.7`, `choice-missing-padding.base64.last.8`, `choice-missing-padding.base64.last.12`, `choice-missing-padding.base64.last.15`, `choice-missing-padding.base64.last.18`, `choice-missing-padding.base64.last.27`, `choice-missing-padding.base64.last.31`, `choice-missing-padding.base64.last.32`, `choice-missing-padding.base64.last.33`, `choice-missing-padding.base64.last.37`, `choice-missing-padding.base64.last.40`, `choice-missing-padding.base64.last.43`, `choice-missing-padding.base64.last.52`, `choice-missing-padding.base64.last.56`, `choice-missing-padding.base64.last.57`, `choice-missing-padding.base64.last.58`, `choice-missing-padding.base64.last.62`, `choice-missing-padding.base64.last.65`, `choice-missing-padding.base64.last.68`, `choice-missing-padding.base64.last.77`, `choice-missing-padding.base64.last.81`, `choice-missing-padding.base64.last.82`, `choice-missing-padding.base64.last.83`, `choice-missing-padding.base64.last.87`, `choice-missing-padding.base64.last.90`, `choice-missing-padding.base64.last.93`, `choice-missing-padding.base64.last.102`, `choice-missing-padding.base64.last.106`, `choice-missing-padding.base64.last.107`, `choice-missing-padding.base64.last.108`, `choice-missing-padding.base64.last.112`, `choice-missing-padding.base64.last.115`, `choice-missing-padding.base64.last.118`, `choice-missing-padding.base64.runs.2`, `choice-missing-padding.base64.runs.4`, `choice-missing-padding.base64.runs.5`, `choice-missing-padding.base64.runs.6`, `choice-missing-padding.base64.runs.12`, `choice-missing-padding.base64.runs.14`, `choice-missing-padding.base64.within.6`, `choice-missing-padding.base64.within.9`, `choice-missing-padding.base64.within.10`, `choice-missing-padding.base64.within.12`, `choice-missing-padding.base64.within.15`, `choice-missing-padding.base64.within.20`, `choice-missing-padding.base64.within.21`, `choice-missing-padding.base64.within.25`, `choice-missing-padding.base64.within.30`, `choice-missing-padding.base64.within.33`, `choice-missing-padding.base64.within.37`, `choice-missing-padding.base64.within.42`, `choice-missing-padding.base64.within.47`, `choice-missing-padding.base64.character.14`, `choice-missing-padding.base64.character.15`, `choice-missing-padding.base64.character.16`, `choice-missing-padding.base64.character.17`, `choice-missing-padding.base64.character.18`, `choice-missing-padding.base64.character.19`, `choice-missing-padding.base64.character.20`, `choice-missing-padding.base64.character.21`, `choice-missing-padding.base64.character.22`, `choice-missing-padding.base64.character.37`, `choice-missing-padding.base64.character.38`, `choice-missing-padding.base64.character.39`, `choice-missing-padding.base64.character.40`, `choice-missing-padding.base64.character.41`, `choice-missing-padding.base64.other.18`, `choice-missing-padding.base64.other.19`, `choice-missing-padding.base64.other.22`, `choice-missing-padding.base64.other.23`, `choice-missing-padding.base64.other.26`, `choice-missing-padding.base64.other.27`, `choice-missing-padding.base64.other.30`, `choice-missing-padding.base64.other.31`, `choice-missing-padding.base64.other.34`, `choice-missing-padding.base64.other.35`, `choice-missing-padding.base64.long.14`, `choice-missing-padding.base64.long.21`, `choice-missing-padding.base64.long.35`, `choice-missing-padding.base64.long.42`, `choice-missing-padding.base64.long.56`, `choice-missing-padding.base64.long.63`, `choice-missing-padding.base64.long.77`, `choice-missing-padding.base64.long.84`, `choice-missing-padding.base64.sized.34`, `choice-missing-padding.base64.sized.37`, `choice-missing-padding.base64.sized.39`, `choice-missing-padding.base64.sized.42`, `choice-missing-padding.base64.sized.49`, `choice-missing-padding.base64.sized.52`, `choice-missing-padding.base64.issue.6`, `choice-missing-padding.base64.issue.7`, `choice-missing-padding.base64.issue.8`, `choice-missing-padding.base64.octets.5`, `choice-missing-padding.base64.octets.10`, `choice-missing-padding.base64.octets.11`, `choice-missing-padding.base64.octets.13`, `choice-missing-padding.base64.octets.14`, `choice-missing-padding.base64url.last.2`, `choice-missing-padding.base64url.last.6`, `choice-missing-padding.base64url.last.7`, `choice-missing-padding.base64url.last.8`, `choice-missing-padding.base64url.last.12`, `choice-missing-padding.base64url.last.15`, `choice-missing-padding.base64url.last.18`, `choice-missing-padding.base64url.last.27`, `choice-missing-padding.base64url.last.31`, `choice-missing-padding.base64url.last.32`, `choice-missing-padding.base64url.last.33`, `choice-missing-padding.base64url.last.37`, `choice-missing-padding.base64url.last.40`, `choice-missing-padding.base64url.last.43`, `choice-missing-padding.base64url.last.52`, `choice-missing-padding.base64url.last.56`, `choice-missing-padding.base64url.last.57`, `choice-missing-padding.base64url.last.58`, `choice-missing-padding.base64url.last.62`, `choice-missing-padding.base64url.last.65`, `choice-missing-padding.base64url.last.68`, `choice-missing-padding.base64url.last.77`, `choice-missing-padding.base64url.last.81`, `choice-missing-padding.base64url.last.82`, `choice-missing-padding.base64url.last.83`, `choice-missing-padding.base64url.last.87`, `choice-missing-padding.base64url.last.90`, `choice-missing-padding.base64url.last.93`, `choice-missing-padding.base64url.last.102`, `choice-missing-padding.base64url.last.106`, `choice-missing-padding.base64url.last.107`, `choice-missing-padding.base64url.last.108`, `choice-missing-padding.base64url.last.112`, `choice-missing-padding.base64url.last.115`, `choice-missing-padding.base64url.last.118`, `choice-missing-padding.base64url.runs.2`, `choice-missing-padding.base64url.runs.4`, `choice-missing-padding.base64url.runs.5`, `choice-missing-padding.base64url.runs.6`, `choice-missing-padding.base64url.runs.12`, `choice-missing-padding.base64url.runs.14`, `choice-missing-padding.base64url.within.6`, `choice-missing-padding.base64url.within.9`, `choice-missing-padding.base64url.within.10`, `choice-missing-padding.base64url.within.12`, `choice-missing-padding.base64url.within.15`, `choice-missing-padding.base64url.within.20`, `choice-missing-padding.base64url.within.21`, `choice-missing-padding.base64url.within.25`, `choice-missing-padding.base64url.within.30`, `choice-missing-padding.base64url.within.33`, `choice-missing-padding.base64url.within.37`, `choice-missing-padding.base64url.within.42`, `choice-missing-padding.base64url.within.47`, `choice-missing-padding.base64url.character.14`, `choice-missing-padding.base64url.character.15`, `choice-missing-padding.base64url.character.16`, `choice-missing-padding.base64url.character.17`, `choice-missing-padding.base64url.character.18`, `choice-missing-padding.base64url.character.19`, `choice-missing-padding.base64url.character.20`, `choice-missing-padding.base64url.character.21`, `choice-missing-padding.base64url.character.22`, `choice-missing-padding.base64url.character.37`, `choice-missing-padding.base64url.character.38`, `choice-missing-padding.base64url.character.39`, `choice-missing-padding.base64url.character.40`, `choice-missing-padding.base64url.character.41`, `choice-missing-padding.base64url.other.18`, `choice-missing-padding.base64url.other.19`, `choice-missing-padding.base64url.other.22`, `choice-missing-padding.base64url.other.23`, `choice-missing-padding.base64url.other.26`, `choice-missing-padding.base64url.other.27`, `choice-missing-padding.base64url.other.30`, `choice-missing-padding.base64url.other.31`, `choice-missing-padding.base64url.other.34`, `choice-missing-padding.base64url.other.35`, `choice-missing-padding.base64url.long.14`, `choice-missing-padding.base64url.long.21`, `choice-missing-padding.base64url.long.35`, `choice-missing-padding.base64url.long.42`, `choice-missing-padding.base64url.long.56`, `choice-missing-padding.base64url.long.63`, `choice-missing-padding.base64url.long.77`, `choice-missing-padding.base64url.long.84`, `choice-missing-padding.base64url.sized.34`, `choice-missing-padding.base64url.sized.37`, `choice-missing-padding.base64url.sized.39`, `choice-missing-padding.base64url.sized.42`, `choice-missing-padding.base64url.sized.49`, `choice-missing-padding.base64url.sized.52`, `choice-missing-padding.base64url.issue.6`, `choice-missing-padding.base64url.issue.7`, `choice-missing-padding.base64url.issue.8`, `choice-missing-padding.base64url.octets.5`, `choice-missing-padding.base64url.octets.10`, `choice-missing-padding.base64url.octets.11`, `choice-missing-padding.base64url.octets.13`, `choice-missing-padding.base64url.octets.14` |
| Under `allow_missing_padding`, `length`, `min_length` and `max_length` count the octets from the text's size as with it off. The row marks every case answered by an item the point lists: each set case of base64 or base64url that sets one of the three | ltr8-io/ltr8-bytes#55, point 5, proposed | `choice-missing-padding.base64.sized.1`, `choice-missing-padding.base64.sized.2`, `choice-missing-padding.base64.sized.3`, `choice-missing-padding.base64.sized.4`, `choice-missing-padding.base64.sized.5`, `choice-missing-padding.base64.sized.6`, `choice-missing-padding.base64.sized.7`, `choice-missing-padding.base64.sized.8`, `choice-missing-padding.base64.sized.9`, `choice-missing-padding.base64.sized.10`, `choice-missing-padding.base64.sized.11`, `choice-missing-padding.base64.sized.12`, `choice-missing-padding.base64.sized.13`, `choice-missing-padding.base64.sized.14`, `choice-missing-padding.base64.sized.15`, `choice-missing-padding.base64.sized.16`, `choice-missing-padding.base64.sized.17`, `choice-missing-padding.base64.sized.18`, `choice-missing-padding.base64.sized.19`, `choice-missing-padding.base64.sized.20`, `choice-missing-padding.base64.sized.21`, `choice-missing-padding.base64.sized.22`, `choice-missing-padding.base64.sized.23`, `choice-missing-padding.base64.sized.24`, `choice-missing-padding.base64.sized.25`, `choice-missing-padding.base64.sized.26`, `choice-missing-padding.base64.sized.27`, `choice-missing-padding.base64.sized.28`, `choice-missing-padding.base64.sized.29`, `choice-missing-padding.base64.sized.30`, `choice-missing-padding.base64.sized.31`, `choice-missing-padding.base64.sized.32`, `choice-missing-padding.base64.sized.33`, `choice-missing-padding.base64.sized.34`, `choice-missing-padding.base64.sized.35`, `choice-missing-padding.base64.sized.36`, `choice-missing-padding.base64.sized.37`, `choice-missing-padding.base64.sized.38`, `choice-missing-padding.base64.sized.39`, `choice-missing-padding.base64.sized.40`, `choice-missing-padding.base64.sized.41`, `choice-missing-padding.base64.sized.42`, `choice-missing-padding.base64.sized.43`, `choice-missing-padding.base64.sized.44`, `choice-missing-padding.base64.sized.45`, `choice-missing-padding.base64.sized.46`, `choice-missing-padding.base64.sized.47`, `choice-missing-padding.base64.sized.48`, `choice-missing-padding.base64.sized.49`, `choice-missing-padding.base64.sized.50`, `choice-missing-padding.base64.sized.51`, `choice-missing-padding.base64.sized.52`, `choice-missing-padding.base64.sized.53`, `choice-missing-padding.base64.sized.54`, `choice-missing-padding.base64.sized.55`, `choice-missing-padding.base64.sized.56`, `choice-missing-padding.base64.sized.57`, `choice-missing-padding.base64.sized.58`, `choice-missing-padding.base64.sized.59`, `choice-missing-padding.base64.sized.60`, `choice-missing-padding.base64.sized.61`, `choice-missing-padding.base64.sized.62`, `choice-missing-padding.base64.sized.63`, `choice-missing-padding.base64url.sized.1`, `choice-missing-padding.base64url.sized.2`, `choice-missing-padding.base64url.sized.3`, `choice-missing-padding.base64url.sized.4`, `choice-missing-padding.base64url.sized.5`, `choice-missing-padding.base64url.sized.6`, `choice-missing-padding.base64url.sized.7`, `choice-missing-padding.base64url.sized.8`, `choice-missing-padding.base64url.sized.9`, `choice-missing-padding.base64url.sized.10`, `choice-missing-padding.base64url.sized.11`, `choice-missing-padding.base64url.sized.12`, `choice-missing-padding.base64url.sized.13`, `choice-missing-padding.base64url.sized.14`, `choice-missing-padding.base64url.sized.15`, `choice-missing-padding.base64url.sized.16`, `choice-missing-padding.base64url.sized.17`, `choice-missing-padding.base64url.sized.18`, `choice-missing-padding.base64url.sized.19`, `choice-missing-padding.base64url.sized.20`, `choice-missing-padding.base64url.sized.21`, `choice-missing-padding.base64url.sized.22`, `choice-missing-padding.base64url.sized.23`, `choice-missing-padding.base64url.sized.24`, `choice-missing-padding.base64url.sized.25`, `choice-missing-padding.base64url.sized.26`, `choice-missing-padding.base64url.sized.27`, `choice-missing-padding.base64url.sized.28`, `choice-missing-padding.base64url.sized.29`, `choice-missing-padding.base64url.sized.30`, `choice-missing-padding.base64url.sized.31`, `choice-missing-padding.base64url.sized.32`, `choice-missing-padding.base64url.sized.33`, `choice-missing-padding.base64url.sized.34`, `choice-missing-padding.base64url.sized.35`, `choice-missing-padding.base64url.sized.36`, `choice-missing-padding.base64url.sized.37`, `choice-missing-padding.base64url.sized.38`, `choice-missing-padding.base64url.sized.39`, `choice-missing-padding.base64url.sized.40`, `choice-missing-padding.base64url.sized.41`, `choice-missing-padding.base64url.sized.42`, `choice-missing-padding.base64url.sized.43`, `choice-missing-padding.base64url.sized.44`, `choice-missing-padding.base64url.sized.45`, `choice-missing-padding.base64url.sized.46`, `choice-missing-padding.base64url.sized.47`, `choice-missing-padding.base64url.sized.48`, `choice-missing-padding.base64url.sized.49`, `choice-missing-padding.base64url.sized.50`, `choice-missing-padding.base64url.sized.51`, `choice-missing-padding.base64url.sized.52`, `choice-missing-padding.base64url.sized.53`, `choice-missing-padding.base64url.sized.54`, `choice-missing-padding.base64url.sized.55`, `choice-missing-padding.base64url.sized.56`, `choice-missing-padding.base64url.sized.57`, `choice-missing-padding.base64url.sized.58`, `choice-missing-padding.base64url.sized.59`, `choice-missing-padding.base64url.sized.60`, `choice-missing-padding.base64url.sized.61`, `choice-missing-padding.base64url.sized.62`, `choice-missing-padding.base64url.sized.63` |
| A parser of base32 or base16 is not made with `allow_missing_padding` set, as options that admit nothing make none, and is made as without it where it is `false`, which a host whose options are one type cannot tell from unset | this README, Missing padding; #55 proposes no base32 option and says nothing of a parser given it | `choice-missing-padding.base32.set.1`, `choice-missing-padding.base32.set.2`, `choice-missing-padding.base32.off.1`, `choice-missing-padding.base32.off.2`, `choice-missing-padding.base32.off.3`, `choice-missing-padding.base32.off.4`, `choice-missing-padding.base16.set.1`, `choice-missing-padding.base16.set.2`, `choice-missing-padding.base16.off.1`, `choice-missing-padding.base16.off.2`, `choice-missing-padding.base16.off.3` |

## The families

| Family | Cases | What it aims at | Answers from |
|---|---:|---|---|
| [`alphabets`](alphabets.json) | 554 | Each ASCII character in a quantum of each format, of the alphabet or not | RFC 4648 sections 3.3, 4, 5, 6, 8 |
| [`beyond-ascii`](beyond-ascii.json) | 320 | Characters beyond ASCII in each place of a quantum, added to one, about 24 characters in base64, before the index of a base32 text's padding, and one of each leading octet of UTF-8 | section 3.3; the length in code points |
| [`choice-length-limit`](choice-length-limit.json) | 411 | Numbers of octets at a limit and either side, counted in code points, in texts beyond ASCII, with characters of each leading octet of UTF-8, malformed and padded, and in base64 and base64url texts of 24 characters or more, which a port may hand to its host's decoder; the default and the upper bound, by the options that make a parser and those that make none | this README, The options |
| [`choice-missing-padding`](choice-missing-padding.json) | 927 | The texts of `missing-padding`, each under the id it has there, read with `allow_missing_padding` set; #55's table with it `false`; and base32 and base16 with it set, which make no parser, and `false` | ltr8-io/ltr8-bytes#55, proposed and not ruled; this README, Missing padding |
| [`choice-trailing-bits`](choice-trailing-bits.json) | 62 | Final characters with bits beyond the last octet set, accepted | the library's choice, under section 3.5 |
| [`first-fault`](first-fault.json) | 35 | Texts with two faults, refused for the one judged first | this README's order |
| [`host-decoders`](host-decoders.json) | 149 | Texts that a language's own decoder takes: line feeds, carriage returns, spaces and tabs, alone and in runs that leave the length whole, lines as MIME writes them, and padding short of a quantum or past one | sections 3.2, 3.3, 4, 5, 6, 8 |
| [`lengths`](lengths.json) | 70 | Every length to three quanta and one more | sections 4, 5, 6, 8 |
| [`long-texts`](long-texts.json) | 324 | Base64 and base64url texts of whole quanta just under, at and past 24 characters and 64 octets, from which a port may hand a text to its host's decoder: accepted, and refused for each reason in the first quantum, inside and in the last, as text and as octets that are no UTF-8 | sections 4, 5; this README, The reasons |
| [`missing-padding`](missing-padding.json) | 896 | Base64 and base64url texts whose last quantum is each length with each number of `=`, after whole quanta either side of 24 and 64 characters; more `=`; a quantum and more after it; characters outside the alphabet in each place; the options of length; #55's table; texts of RFC 7515 and RFC 9651; octets that are no UTF-8; each read with no option | sections 3.2, 3.3, 4, 5 |
| [`module-tables`](module-tables.json) | 48 | Refusals and reads first stated as one port's test tables, of which no port is the reference | as each case's format |
| [`no-utf8`](no-utf8.json) | 555 | Octets that are no UTF-8: an octet that continues nothing, alone and in each place, a character cut short, overlong forms, encoded surrogates and octets that UTF-8 never has, a whole character among them, faults at once, and sizes that an option refuses | section 3.3; this README, The formats and The options |
| [`octets`](octets.json) | 724 | Every octet value, every length to 20, long runs, base16 in each case | sections 4, 5, 6, 8; the text Python writes |
| [`options`](options.json) | 226 | `length`, `min_length`, `max_length` at their bounds, together, before the form of the text, and refused | this README |
| [`padding`](padding.json) | 145 | `=` in every place of a final quantum and the one before it, alone and in runs, one of more than 4,096 among them | sections 3.2, 4, 6 |
| [`rfc-vectors`](rfc-vectors.json) | 28 | RFC 4648 section 10's test vectors | section 10 |
| [`sampled`](sampled.json) | 600 | Texts drawn at random from each alphabet, `=` and a few others, to 64 characters | as each case's format |
| Total | 6,074 | | |

Every verdict and every value in the suite is computed twice: by `../tools/write_cases.py`'s own
scan, written from this README, and by Python's codecs (`binascii.a2b_base64` in strict mode,
`base64.b32decode`, `base64.b16decode`), which share nothing with it, and the text written by
Python's encoders. The strict mode of Python 3.11 takes padding past a whole quantum, so the writer
refuses that before it asks. A case is written only where the two agree. The reason and the index
are the scan's, by the rules above; the RFC names neither.

With `allow_missing_padding` set, the scan reads the text as Missing padding says, and the second
means follows RFC 7515 appendix C: `=` added at the end of the text to make a whole number of
quanta, and the result read by the same codecs. It parts from appendix C where a text of 4n + 1
characters ends in `=`: appendix C refuses every text of 4n + 1 characters, and the second means
refuses one only where it does not end in `=`, and reads the other with three `=` added. The
verdicts agree, since such a text, padded, holds a `=` that begins a quantum or follows padding. The
reason and the index are held a second way too: the scan of the text with its `=` added, and the
option off, gives the same, but where the text is refused for its length. Each answer of #55's table
is the one the issue proposes, or the writer stops.

The writer stops where a family of #54 or #55 lacks a kind of case it is meant to hold. Of
`long-texts`, for each format and each of its lengths: a text accepted, and a text refused for each
of `CHARACTER`, `PADDING` and `TRAILING` in the first quantum, inside and in the last; as octets,
the same. Of `choice-missing-padding`, for each format: each length of the last quantum with no `=`
to three, below 24 characters, from 24 to 64 and past 64, and with four or more; the trailing bits
of each quantum the option admits, zero and not, in each of the three; a character outside the
alphabet before the last quantum, in it, and after a `=`, in a text refused for its length and in
one that is not; each of the other alphabet's two characters, a space, a line feed and one beyond
ASCII; each reason and each constraint, and `LENGTH`, `CHARACTER` and `PADDING` as octets; #55's
table with the option `false`, each answered as with it unset; base32 and base16 with it set, making
no parser, and `false`; and in `missing-padding` the same text under each id, read with no option.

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
