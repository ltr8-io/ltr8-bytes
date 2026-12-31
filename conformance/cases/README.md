# The conformance suite

This directory is the conformance suite of ltr8-bytes: cases of texts, octets and answers, in JSON,
that every port must answer as stated. Each port has one test, its reader, that reads every file
here and checks every case against the library. This README is everything a reader's author needs.
Its first sections are the contract every ltr8 hub's suite shares, held byte for byte with
ltr8-io-standards' `docs/case-format.md`; the later ones are this hub's formats, options, values,
reasons and families.

A port reads the suite at a hub commit it pins, or from a checkout this hub's checker has passed.

The cases are written to version 3 of the case format.

<!-- common: begin -->
## The version

This is version 3 of the case format. The version is raised when a reader written to the last one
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
  as this README's table of options says for the format, for its read and its write alike. An
  option the object does not name is unset, and one this README gives a default then holds it.
  Which reads and writes the question is asked of follows from the object (Judging a case). An
  option whose value is a list is the set the list holds, never a way of saying the option is unset.
  A list this README says admits what it holds admits nothing when it is empty, so no parser is made
  with it and the case refuses the options; a list that excludes what it holds excludes nothing when
  it is empty, and the parser is made as the options are written.
- At most one of:
  - `input`: a text value (below), read by the format.
  - `octets`: a string of lower-case base16 digits, the octets read by a format this README says
    reads octets. It is used only where the octets are no UTF-8 of a text; a text's octets are
    stated as its `input`.
  - `value`: a value, in the shape this README gives the format, written by it under the case's
    `options`, or under none where it holds none.
- Then:
  - with `input` or `octets`, exactly one of `refused` and `accepted`, and `written` beside
    `accepted` exactly where this README says, of the format, that an accepted read holds it. A
    format may write values, through `value` cases, while its reads hold none, as where two hosts'
    types write two texts for one value read: one that reduces a rational and one that keeps its
    terms as read;
  - with `value`, exactly one of `refused` and `written`;
  - with none of the three, `refused`, holding `options`: the options build no parser.
- `refused`: an object with exactly one of these, in this order:
  - `reason`, a string, and `index`, an integer of zero or more. With `input` or `octets`, the
    reason is one of the format's reasons of a read in this README, and the port refuses the text
    with its syntax refusal, of that reason, at that index, and `index` is absent exactly where
    this README says the reason names no position. With `value`, the reason is a reason of a read
    of the format or one of its writer's reasons (Judging a case, A writer's reason), the port's
    write refuses the value for it, and `index` is absent: a value has no position, and the case
    states no text the write would have made. Where the reason is a read's, the port's refusal
    still carries its index into that text (Indexes and lengths), which the reader does not
    compare.
  - `constraint`, a string, the name of the option broken, as `options` names it, which the case
    sets or which has a default; or of a rule this README lists for the format: one its parser holds
    every value to, which no option sets. The port refuses with its constraint refusal, naming that
    option or rule, and no index. What breaks it is the value read, from a text of the format,
    unless this README says that the constraint is on the text, or that it is judged of the text
    before its form, as a length in the value's unit counted from the text's size: then the text is
    refused for it whether or not it is of the format, and a text not of the format gives no value.
    With `value`, the port's write refuses the value for it: the value breaks it, or the text the
    write would write breaks a length. A port names a constraint as it names the option or the rule,
    in its own casing: `max_length` is `MAX_LENGTH` or `maxLength`, and nothing else.
  - beside a `constraint` that bounds a length, `min_length`, `max_length` or `length`, and
    beside no other, `count`: an integer of zero or more, the count the bound was held to
    (Indexes and lengths). A read's refusal for a length of two units that the text is within
    holds none.
  - `options`, the value `true`: building a parser with the case's options is refused.
- `accepted`: the value read, in the shape this README gives the format. A format that answers
  only whether a text is of it reads no value: its `accepted` is `true` where the text is of it
  and `false` where it is not, and its `refused` is only ever the options.
- `written`: a text value, the text the format writes for the value under the case's options: the
  value read, for a case with `input` or `octets`, or `value`.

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
outside the text, or inside a character, fails the case; the reader takes for no index only the
port's sign of none, below.

A refusal's index has one rule, in every port. It counts from the start of the text, and not from
the start of a range of it that is read or written: of a read and of a write of a text, the text is
the caller's own. A refusal whose reason names no place carries no index: a port gives -1 where its
index is an integer that cannot be absent, as in Java and Go, and an absent index otherwise, as
`undefined` and `None`. A caller passes it through unchanged and reads no character by it. A write
of a text is refused as the read of that text, with the read's index. A write of a value refused for
a reason a read gives is refused as the read of the text the write would have made: the same reason,
and the same index, into that text. A case states no index for a writer's reason; a port's refusal
for one carries an index only where the hub's README says what it names, into the value the write
was given and counted as every index is, and no index otherwise. The index a caller's refusal is
handed counts from the start of the text it is handed with: where a write of a range hands it the
range's text, the index is into that text, and the library's own refusal, which carries the caller's
whole text, counts from that text's start. A case states the index of a read and of a write of a
text; it states none of a write of a value, since it states no text the write would have made, and
the reader compares none there, so that a port's own tests hold it.

A length a format judges a text by, a whole number of quanta or a maximum, counts code points too,
unless this README says otherwise for the format. Most texts are ASCII, where every unit agrees. A
length an option states of the value counts the value's own unit, which this README names for the
option.

A length an option states of the text counts its code points too, in every port. A lone surrogate
counts one, and so does a surrogate pair. Where the input is `octets`, each well-formed character of
their UTF-8 counts one, and so does each maximal subpart of an ill-formed sequence (the Unicode
Standard, section 3.9), the one U+FFFD a decoder puts in its place: `E2 82` is one, and `ED A0 80`,
the octets of an encoded surrogate, three.

A refusal for a length holds its `count` in the unit of the length it bounds, but as the next
paragraph says of a length of two units. Of a read, it is the code points of the text read, counted
as above, or the value's own unit where this README says the option counts the value. Of a write, it
is the same count of the text the write would have written, or of the value where the option counts
the value. The bound the count was held to is no key of a case (Judging a case, A refusal's
figures).

A length this README says counts the text in one read and the value in another, as a `max_length`
that holds a text's code points and, of a read that makes a value of more digits than its text, the
value's digits written out, is a length of two units. A refusal for one holds its `count` where the
text itself breaks the bound: the text's code points. Where the text is within the bound and the
value written out broke it, the refusal holds no `count`: the case states none, a port's refusal
carries none, which is the absent figure of its language, and a reader holds that it is absent. A
write of a text refuses as the read does. A write's refusal of a value for such a length always
holds one: the code points of the text it would have written. For an accepted text, a text written
and a write, a length of two units is a length on the text. A read whose text breaks the bound is
refused for a constraint on the text, and is not read again. A read whose text is within the bound
is refused for a constraint on the value, which broke it: it is read again and written again
(Judging a case, Refused, with a constraint), the length left out holding its default, or the figure
this README gives the read again, and not its ceiling, and the write's refusal is taken by its
constraint and a count that breaks the case's bound, since the case states none.

## Judging a case

A case with no `options` is asked of every read and every write the port has for the format: its
plain ones, and those of a parser made with no option. A case with `options` is asked of the
parser made with them alone. A parser is what a port makes from options to read the format, and to
write it where the format writes; in a port that has formats, it is the format made from them. The
questions a port may answer for a format are these, and the hub's `docs/surface.md` gives each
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
- a write of a value, of each host type the port writes for the format, into a text and, where the
  port writes octets, into octets;
- a write by parts;
- a write of a text, which writes the text as given;
- the check of a write, which answers whether a value, its parts or a text would be written.

In a language that raises nothing, as Go and Rust, the read that raises a refusal is the one that
returns it as an error. What this contract says of a refusal raised holds of one returned.

A reader asks a case through every one of these its port has. A port that lacks a question
declares nothing for it and skips no case: it may have no read of a range, no refusal answered
without raising, no write by parts, no write of a text, or no check of a write. A port that has
the question but cannot ask a case of it declares a capability (below): one whose write takes no
options declares `write_options`, and skips each `value` that holds an option this README's list
of the writer's options does not. The reader holds each answer to the case:

- **Refused, with a reason.** The raising read raises the port's syntax refusal for the format,
  whose reason is the case's and whose index is the case's, or has none where the case states none.
  The refusal answered without raising gives the same. Every other read refuses. A port that gives
  the format no raising read, only a boolean or an absent value, is held to the verdict alone.
- **Refused, with a constraint.** The raising read raises the port's constraint refusal, naming the
  case's option or rule and carrying the case's `count` where it holds one, and no count where the
  case holds none, of a length of two units, and the refusal answered without raising gives the
  same. Every other read refuses. The judgement of the value names the same too. To have the value,
  the reader reads the text again with the case's options, leaving out each that names a constraint
  on the value. One that names a constraint on the text stays, and so does one that says how a text
  is read. The reader then asks the judgement of that value by all the case's options, and writes
  that value through every write of the parser made with them all, and of no other: no bound is
  lifted for the write again, as a spelling out of bounds lifts one, and nothing it refuses is read
  back. Each write refuses as the rule of
  a write (below) says, in the read's order: the reader takes the case's constraint, with the case's
  `count` where it holds one, and of a length of two units the case holds no count for, with a count
  that breaks the case's bound, or a refusal for a length that the case sets, which the text the
  write would write breaks, and nothing else. For such a length it compares no `count`, since the
  case states no text written. A hub writes no case refused for a constraint on the value read whose
  value, written again under all the case's options, has a text that breaks a length held by its
  default, which the case does not set. Where a format has such a value, the hub states that write
  as a `value` case of its own, refused for that length with its `count`. The hub's checker cannot
  see such a case, since a refused read states no value: the hub's generator holds it. A length this
  README says counts the value is a constraint on the value as any other: its value is read again
  and written again, and the write's `count`, of the same value, is the case's. The reader asks
  neither where the constraint is on the text, as a length that counts the text is, since no value
  is judged and a write chooses its own spelling, nor where no read of the port gives the value, as
  where each holds the rule that is broken, or where the text, read without the constraint, is
  refused. Where a constraint left out is itself a length, its default holds in the read again, as
  for any option the case does not set, and not its ceiling; where this README says the read again
  sets it to a figure of its own, as the format's greatest length, the reader reads again so.
- **Refused, the options.** Making the parser with the case's options is refused. This is a
  verdict alone: a case never states why options admit nothing, and the names a port gives to why
  are its own, in its language's idiom.
- **Accepted.** Every read accepts, and the value read equals `accepted` as this README says for the
  format; the judgement of it by the case's options names nothing. Where the case holds `written`,
  every write of the parser the case is asked of, given the value read, writes exactly that text,
  but where the case is a spelling out of bounds (below). Wherever a reader asks a parser to write
  `written`, here and in a spelling out of bounds, it asks that same parser to read `written`, and
  holds the value it reads to the value the case's read gave, as the rule of a write says: the same
  value. The equality is of the values, as this README states them. Where `accepted` states a form
  and not only a value, as of a part not written or a magnitude as written, the read back is held to
  what this README says a read back of the form gives, and not to the form: a hub whose `accepted`
  is a form states that in its README. A `value` case is no part of this: its write may round. A
  format that answers whether answers `true` or `false` through every read, as `accepted` states.
- **A value.** The reader makes the port's value from `value`, as this README says, and writes it
  through every write of the parser the case is asked of: each writes exactly `written`, or each
  refuses as `refused` states. A refusal with a reason gives that reason; one with a constraint
  names it, with the case's `count` where it holds one. A write's refusal for a reason of a read
  names the index that read gives, into the text the write would have written (Indexes and
  lengths); a case names none, and the reader compares none.

**The rule of a write.** A write of a value appends a text that the same parser reads back as the
same value. It judges the value as that read would judge the text it would write, in the read's
order, a length first, once no writer's reason refuses it: it refuses where that read would refuse
the text, with the refusal the read would give, and it refuses a value the format cannot spell, for
a writer's reason (below). A writer's reason is judged first, before the lengths and every option: a
value the form cannot spell has no text to judge, and a value past the library's range is refused
for it whatever its text's length. So where a value read is refused for a `max`, and the text its
write would write is shorter than the case's `min_length`, the write is refused for `min_length`. A
write past a bound on a run of digits is refused for the reason `## The bounds of a run of digits`
gives, with the read's kind (The kind of a write's refusal), and no index is compared. Its one
exception is a spelling out of bounds. The cases state the rule, and the reader holds it by them and
by the questions below.

**The kind of a write's refusal.** A writer's reason, a row of `## The writer's reasons`, is given
with the port's refusal for a value it cannot write, whose name the hub's `docs/surface.md` gives,
whether a read has a reason of that name or not. A reason of a read that is no row of that table is
given with the port's syntax refusal, of that reason, or with its limit refusal where this README
lists the reason as a limit (A limit). A constraint is given with the port's constraint refusal,
naming it, or with its limit refusal where this README lists it as a limit. No index of a write's
refusal is compared. A write that refuses with another kind than this, or with another reason or
constraint, fails the case, and so does one that refuses where the case states `written`, or writes
where it states a refusal. A port that declares `write_reasons` is held to the verdict alone.

**A spelling out of bounds.** A case may hold a bound that judges a text's spelling, a length, a run
of digits or a text's exact value, by setting it or, but for a text's exact value, by its default,
which the text read keeps and `written` breaks: a duration read from `P1D` under a `max_length` of 3
is written `PT24H`. Then the write of the value read is refused for that bound. For a length, it is
refused with the constraint the bound is named for, and the code points of `written` as its `count`.
For a run of digits, it is refused with the reason this README gives the bound, and no index is
compared. For a text's exact value, it is refused with the constraint the bound is named for, and no
count, where the suite states it so (below). This README names each option of a format that bounds a
run of digits, and the reason a run out of bounds gives, under the heading
`## The bounds of a run of digits`, outside this contract, in a table of `Option`, `Of` and
`Reason`: the option in backquotes, the formats, each in backquotes, and the reason, a reason of a
read, in backquotes. The hub's checker holds the table and the bounds its `check.py` names to each
other. A hub whose formats bound no run of digits has no such section.

The parser that writes `written` is made with the case's options, each bound that `written` breaks
lifted: a `max_length` on the text, which the case sets or which holds by its default, to the
format's ceiling (A limit), since no parser of the format is made with more, and any other bound
that the case sets, a `min_length`, a `length`, a bound on a run of digits or of a text's exact
value, left out. It writes exactly `written`, and reads `written` back as the value read (Accepted).
Where `written` is longer than the ceiling, no parser can be made that reads it; where this README
states no ceiling for the case's options, as where each row of the format in the table of ceilings
names a `with` option the case does not set, the case has no figure to lift `max_length` to; and
where it breaks a bound but `max_length` that holds by its default, the case states no figure to
lift the default to: then the reader asks the refused write alone, and no parser is asked to write
`written` or to read it back. A length that this README says counts the value judges no spelling,
and is no part of this exception: the value read is the value written. The ceiling is this
exception's alone: the read again of a value refused for a constraint, and its write again, take
none (Refused, with a constraint).

A bound may judge a text's exact value where the value read is rounded, as a step does: a text that
is a multiple of the step may be read as a value whose own text is not. This README names each such
option of a format under the heading `## The bounds of a text's exact value`, outside this contract,
in a table of `Option` and `Of`: the option in backquotes, and the formats, each in backquotes. Such
a bound has no default. The hub's checker holds the table and the bounds its `check.py` names to
each other, and faults such a bound that has a default. For an accepted case that sets such a bound
and holds `written`, the parser made with the case's options but that one writes exactly `written`,
and reads it back as the value read (Accepted), and the write under the case's options follows the
rule of a write: it refuses as the read of `written` under those options refuses. The suite states
that read. Where the write is refused, it holds a case of the same format and options whose `input`
is that `written`, and whose `refused` is that bound alone. A reader looks for it by its format, its
options and its text among the cases refused for that bound: the accepted case itself, whose
`written` may be its `input`, is none, and nor is a case of another format or of other options.
Where there is one so refused, the reader expects the write of the value read refused for that
constraint, and compares no count; where there is none, the write writes `written`. A reader
computes no step. Where the hub gives its own `write`, the hub's checker holds that each accepted
case whose value it refuses for such a bound has that case.

**A write of a text.** For every case with `input`, a port that has a write of a text asks it of the
parser the case is asked of. Where the case is accepted, the write appends the input exactly as
given: not `accepted`, and not `written`. Where it is refused, the write refuses as the read does,
with the same reason and index, or the same constraint and `count`, and no count where the case
holds none. A case with `octets` asks no write of a text. A write of a range of a larger text counts
a refusal's index from the larger text's start, as a read of a range does; a caller's refusal handed
the range's text alone is handed the index into that text (Indexes and lengths). Which of this
README's formats a port's write of a text answers for is the hub's `docs/surface.md`'s to say. A
format whose value holds its text as given may be written by this write alone: where this README
says so of the format, and not of each case, no case of the format holds `written` or `value`, and a
port's write of its value is asked as the write of that text.

The suite asks a write of a value only of a value a read gives or a `value` case states. A hub
states, for each constraint of a format that writes a value, that a write of a value can break, at
least one `value` case refused for it, and the hub's checker holds it, so that a write that skips a
judgement of its format fails. The write again of a value refused for a constraint on the value
reaches such a write too. A write that skips a judgement only on a path that no case reaches passes
still, and a port's own tests hold it. This README lists each constraint of a format that writes a
value that no write of a value can break, and why, under the heading
`## The constraints no write breaks`, outside this contract, in a table of `Constraint`, `Of` and a
last cell that says why: the constraint in backquotes, and the formats, each in backquotes. No
`value` case is refused for one, and the hub's checker holds both. A README with none has no such
section.

**A write by parts.** Which parts a write takes, and in which types, is each port's own, as a
read's value function is, and no case states them. A port that has a write by parts asks it of
every case whose value its parts can be made from, a `value` or the value read, and holds it to the
case's answer. Parts that make no value, as a month of 13, are the port's own to refuse.

**One answer.** A refused write writes nothing: the text it appends to holds what it held before,
and a destination of octets the octets it held. Every write a port asks of a case gives the case's
one answer, through a host type, its parts, a destination of octets and the write of a text alike,
and the check of a write answers true exactly where the write succeeds.

**A host type that holds less than the value.** A write of a host type that holds less than the
value, as an instant holds no offset, is asked only of the values that type holds exactly, and of
each of those it gives the case's one answer. A value the type cannot hold exactly is no question of
that write: the reader asks it of the port's other writes. A read into such a type is held to the
part of `accepted` that the type holds. What the type loses, and how a caller keeps it, is in the
hub's `docs/differences.md`, as this README says for the format.

**A reader's own tests.** A port's reader proves each comparison it makes, by its own tests and
not by the suite. For each kind of answer it compares, a test gives it a planted answer of that
kind, wrong, in place of the port's, and the reader fails it: the verdict, the reason, the index,
the constraint, the kind of the refusal, the count, the bound where the port's refusal carries
one, the value read, the text written, the check of a write, and a refused write that appends to
its sink. A comparison that no planted answer fails compares nothing. The tests show, too:

- the name a reader records for each question is taken from the call it makes, and the names are
  held to the format's public surface both ways, by reflection, or where a language has none, by
  reading the source or the documentation's data in a test;
- each case is held to the set of entry points its shape must be asked through, and the suite to a
  tally of them;
- each entry point answering wrongly alone fails the reader;
- a ranged entry point is asked inside a larger text, with text on either side, and planted reading
  from the larger text's start and to its end, under each host type it is asked of;
- a caller's refusal, given where the port takes one, is proved to be the one that refuses;
- the end a write into octets answers is planted wrong, and fails the reader;
- a sink that holds text before an accepted write keeps it, and a write that clears it first fails
  the reader;
- every loop of the reader, and of the port's own tests, that advances by an answer of the library
  ends whatever the library answers, and a test plants each answer that would keep it going: a start
  before the last end, an end not past its start, and an end past the range. A fault of the library
  fails a case by name, and does not hang the run or exhaust its memory;
- the case a reader takes as the partner of a bound of a text's exact value is one refused for that
  bound: an accepted case whose `written` is its `input` is not taken for its own partner, and a
  case of another format or of other options is not taken;
- this README's sections are checked inside the entry point that every test uses.

**A writer's reason** is a reason this README lists under the heading `## The writer's reasons`, and
nothing else makes one. The hub lists there each reason a write gives for a value that no read of
the format gives: a year past 9999 where the form has four digits, a lone surrogate in a token. A
name is a writer's reason and a reason of a read only where it is the same fault in both, as a
magnitude past the library's range is, and it then takes a row, and a write gives it as a writer's
reason (The kind of a write's refusal). A reason of a read that a write gives for a value some read
gives, as a digit the case's options bound, takes none. The list is outside this contract and apart
from the reasons of a read, in a table of `Reason`, `Of` and `What is wrong`: the reason in
backquotes, then the formats it is of, each in backquotes. A hub whose formats have none says
`No format of this library has a writer's reason.` in its place. A case refused for a writer's
reason states no index (Indexes and lengths). Each that a case states is a capability of its own
name (Capabilities), and a reason of a read that is no writer's reason is none. The hub's checker
holds the table to the suite: each reason is a writer's reason of each format its row names, a
`value` of each is refused for it, but where its row says no case (below), and each writer's reason
of a format has a row. A reason a port's write gives only for a host value that no value of this
README's shape can state, as an offset with seconds where the shape holds minutes, is no writer's
reason of the suite and has no row: the hub's `docs/differences.md` names it, and the port's own
tests hold it. A value the shape can state is no
such value, however rare: its reason takes a row and a case.

A reason whose value no file of the suite can hold, as a value of more octets than a file is let be,
has a row whose last cell begins `no case:`, with the colon, and then says why. No case states it,
it marks no capability, and no port declares it; the hub's checker holds that no `value` is refused
for it. Each port's own tests hold it, as the hub's `docs/adding-a-port.md` says: the greatest value
written, the next refused for the reason, and the refusal holding nothing of the value. The checker
cannot tell a value no file can hold from a case no one has written. The mark is for the first
alone.

**A refusal's figures** are stated by rule, and only a length's count by a key. A length's bound is
the option the constraint names, as the case sets it or by the default this README states. A limit's
bound is the figure of this README's list of limits (A limit). A bound on the value is the option as
the case sets it, and so is a figure this README states of an option, as an integer's width. A
reader holds a port's count and its bound to these where the port's refusal carries them. Every
library's own refusal for a length carries its count beside its bound, so every port's refusal
carries the count, but a refusal for a length of two units that the value written out broke and the
text did not, which carries the absent figure; a port whose refusal does not carry it yet declares
`count` (Capabilities). The hub's checker holds a count to break its bound, and, where the length
counts the text, to be the code points of the case's text. Of a length of two units it holds a
read's refusal to hold the text's code points where the text breaks the bound and no count where the
text is within it, and a write's to hold a count that breaks the bound. It cannot count the value's
own unit, an identifier after its form or the octets an encoded text decodes to, nor the text a
refused write would have written, nor a run of digits. It cannot judge a `value` by a bound on the
value, set or by default. A hub's `check.py` may give a format its own means of a write, `write`,
and the checker then holds every `value` case of the format to it, both ways: whether it is written
or refused, the reason or the constraint, the text and the count. Without one, a `value` written
past a bound on the value, as a count of seconds past its default `max`, passes it. What else the
checker cannot see, the hub's own `check.py` holds where it can.

What a refusal carries, by this contract, is its reason and its index, or no index where the
reason names no place (Indexes and lengths); or its constraint, and a length's count. A port's own
refusal may also carry three things more that its format hands a caller's refusal beside the text
and its range: the format's form, a host's reason, and a UUID's variant and version bits. It may
carry nothing more of what a caller's refusal is handed, and no case states the three. A refusal
holds nothing of the input, in every port, and is safe to log. Its message states the reason, the
index, counted from the start of the text, and a length or a count. No message, field or cause holds
a character or an octet of the input, quoted or otherwise: no field returns the text, and no
refusal keeps a host's error as its cause. An argument the caller gave, a limit, an index or a code
point, is outside the rule, and so are the three. None of them is a character or an octet of the
input. A UUID's version is four bits of the value and its variant up to three: they are facts of
the value the constraint judged, and the rule against holding the input is of its characters and
octets. A caller that shows its text quotes it itself, with ltr8-unicode-units' quotation. The
words of a message are each port's own, and no case states them. Raising anything else, a refusal
of another type or reason, or any abnormal end, fails the case. A case passes when all of this
holds. Where this README allows a port another answer, a rule that names the port's entry in the
hub's `docs/differences.md` and allows that and nothing wider, a reader holds the port to the rule.

## Capabilities

A capability is a question some cases ask, or a part of an answer some cases state, that a port may
be unable to give. A case's content marks each capability it asks, and there are six kinds:

- `octets`: a case holding `octets`. Reading octets is optional for a port.
- `lone_surrogates`: a case holding a text written as an array of code points, anywhere.
- a writer's reason, named as the reason is: a `value` case refused for that reason, one of its
  format's writer's reasons, a reason of a read too or not. A port whose value cannot hold what the
  writer refuses for that reason lacks it. A `value` refused for a reason of a read that is no
  writer's reason marks none.
- `write_options`: a `value` case holding an option that this README's list of the writer's
  options does not hold for its format. The list is under the heading `## The writer's options`,
  outside this contract, in a table of `Option` and `Of`: the option in backquotes, then the
  formats whose every port's write takes it, each in backquotes. It holds only options this README
  listed as a writer's at version 2. A hub with none says
  `No option of this library is a writer's.` in its place. The hub's checker holds the list and
  the writer's options its `check.py` names to each other. A port whose write takes no options
  lacks `write_options`.
- a capability of the hub's own, which its README states in one sentence: what in a case's content
  marks it, and what a port lacks that cannot ask it.
- a capability of an answer: `write_reasons`, which a `value` case that is refused marks, and
  `count`, which a refusal holding `count` marks. A port lacks `write_reasons` whose write's
  refusal carries no reason or constraint as data, and `count` whose refusal for a length carries
  no count. A read's refusal for a length of two units that holds no count marks nothing.

The hub's README lists each capability a case of its suite marks, under the heading
`## The capabilities`, in a table of one row a capability: its name in backquotes, then the number
of cases it marks. The two capabilities of an answer have their rows in every README, at 0 where
no case marks one. A port declares each capability it lacks, and the hub's `docs/differences.md`
states each port's declarations. A reader is given its port's declarations. It skips exactly the
cases a declaration marks, and judges every other, but a capability of an answer skips no case: a
reader whose port declares `write_reasons` holds every refused write, of a case or asked by a rule
above, to the verdict alone, and one whose port declares `count` compares no count. A port may
declare a capability of an answer whatever the suite marks, since the rules above ask refused
writes and counts of cases that mark neither. A declaration of any other capability that marks no
case of the suite fails the reader, and so does a skip that no declaration marks. No other case is
skipped.

## A limit

A limit is a refusal that no option moves (`docs/limits.md` of ltr8-io-standards): its receiver
must store the value another way, or use another reader. The case format has no kind of refusal for
it.

- The hub's README lists its limits under `## The limits`, outside this contract. A table of
  `Refusal`, `Reads`, `What it holds` and `Bound` has a row for each: the reason or constraint in
  backquotes, and the formats it applies to. A hub with no limit says `No refusal of this library
  is a limit.` in its place. A second table, of `` `max_length` of ``, `Default` and `Ceiling`,
  gives the ceiling of each format that holds a `max_length`, eight times its default. A row's
  first cell names its formats, each in backquotes, and may go on with `with` and one or more
  options, each in backquotes, each an option of each of its formats: its default and its ceiling
  are then a case's only where the case sets each of those options, to other than `false`.
- A limit is a refusal of a read: its remedy is another reader. A writer's reason that is no
  reason of a read is no limit, and a row of one is a fault. A write refused for a limit's
  constraint, or for a limit's reason that is no writer's reason, gives the port's limit refusal,
  as its read does. A write that meets what a read calls a limit, where its name is a writer's
  reason of the format, gives it as a writer's reason (The kind of a write's refusal).
- A case refused for a limit states its refusal as any other: a `reason`, or a `constraint`.
- A reader maps the list onto its port's kind of refusal, and the cases need no other key. A
  limit's bound is the figure the list states. A refusal for a `max_length` at its ceiling holds
  its `count` as every refusal for a length does.
- A `max_length` past its ceiling builds no parser: a case that sets one holds no `input`, `octets`
  or `value`, and is refused its options. So no parser reads a text longer than the ceiling of a
  `max_length` on the text, and none writes one: a case states of such a text a refusal alone, of a
  read, of a write of a value, or of the write of the value read where its `written` is past the
  ceiling (Judging a case, A spelling out of bounds).
- The hub's checker holds the list to the suite: each reason or constraint is one of each format
  the row reads, and a text of each format is refused with it; each ceiling is eight times its
  default, and each option a row names after `with` is one of its formats; each format with a
  `max_length` has a row, whose default the hub's `check.py` names; and a case that sets a
  `max_length` past its ceiling holds no subject.

## Families

A family's name says the format it asks and what it aims at. A family whose answers rest on a
choice the library makes where its standard leaves one open, or on a place where the library
departs from its standard, is named `choice-…`, and its row in this README's table names the
document that makes the choice. Where such a choice is met within a family of the standard's
answers, this README lists it instead, under the heading `## The choices`, in a table of one row a
choice whose last cell names, each in backquotes, the ids of the cases that rest on it; the hub's
checker holds each id to the suite. A hub with no such choice has no such section. Every other
answer is the standard's.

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
- a format, an option, a reason or a constraint this README does not list for the format; a writer's
  reason that is no reason of a read of the format, beside `input` or `octets`;
- a `count` beside a refusal that is not for a length, or a refusal for a length without one, but
  a read's of a length of two units that the text is within, where a `count` is the fault;
- an id not of the form `FAMILY.NAME` of its file's family, or an id that appears twice.

A fault in a file fails the reader. Whether it goes on to judge that file's well-formed cases is
its own choice; it judges every other file.

## What a reader reports

A reader reports how many files it read, how many cases it ran, how many passed, how many it
skipped for each capability its port declares, each capability of an answer it declares, each
fault with its file, and, for each case that failed, its id and what differed: the expected and
the actual verdict, reason, index, constraint, count, value or text, and the entry point that
answered so, a write among them. It passes only when no case failed and the
suite held no fault.
<!-- common: end -->

## The formats

Each format reads a text to octets and writes octets as text. Every accepted case holds `written`,
and a `value` case holds octets to be written (A write).

| Format | RFC 4648 | Alphabet | Quantum | Padding |
|---|---|---|---|---|
| `base64` | section 4 | `A`-`Z` `a`-`z` `0`-`9` `+` `/` | 4 | the last quantum is 4 characters, 3 and `=`, or 2 and `==` |
| `base64url` | section 5 | `A`-`Z` `a`-`z` `0`-`9` `-` `_` | 4 | as base64 |
| `base32` | section 6 | `A`-`Z` `2`-`7` | 8 | the run of `=` that ends the text is 0, 1, 3, 4 or 6 long |
| `base16` | section 8 | `0`-`9` `A`-`F` `a`-`f` | 2 | none |

- **A value** is the octets, written as lower-case base16, two digits an octet, the empty string
  for none. `accepted` and `value` are such strings. A port makes its value of a `value` as its
  host's octets, every octet from 00 to FF, and writes it through every write it has.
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
  refused for `LENGTH`; and BF alone is one character, and refused for `LENGTH`. The options of
  length count by the same characters, so `4` and then E2 82 are two characters and one octet by
  their size, and not three and one octet, refused for `max_length` under a `max_length` of 0 with a
  count of 1, and under a `length` of 1 for `CHARACTER` at 1 (the groups
  `no-utf8.<format>.counted`).
- **Base64 and base64url** are judged from the left: a `=` that begins a quantum, follows its first
  character, or follows its second without a second `=`, is misplaced, and so is any character
  after the padding. Each refuses the other's two characters. Under `allow_missing_padding` the
  last quantum's padding may be absent or short, as Missing padding says.
- **Base32** is judged for its length, then for the run of `=` that ends it, then from the left, so
  a `=` before that run is a character outside the alphabet.
- **Bits beyond the last octet** in a final character need not be zero (RFC 4648 section 3.5 lets
  a decoder refuse them, and this library does not): `TR==` reads as the octet `TQ==` names. The
  `choice-trailing-bits` family holds these.
- **Writing** pads always, under `allow_missing_padding` too, writes base32 in upper case and
  base16 in lower case, writes the bits after the last octet as zero, and breaks no line. RFC 4648
  section 8's table writes base16 in upper case; the lower case is the library's choice, and every
  base16 case's `written` rests on it.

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

A parser of any format takes the first three options, each an integer of octets. Each is a length
that counts the value, the octets, and not the text's code points (the contract's Indexes and
lengths). A read judges them of the number of octets the text holds by its size, before the text is
parsed, so a text they refuse is refused for that, whatever else is wrong with it, a text that is
not of the format among them. A write judges them of the octets it is given (A write). In the
contract's words each of the three is a constraint on the value, counted in octets, that a read
judges of the text's size before its form: the text is refused for it whether or not it is of the
format, with the octets its size holds as the count. A text not of the format gives no value, so no
value is judged or written again. A parser of base64 and base64url takes the fourth as well, a
boolean, which Missing padding describes; a parser of base32 or base16 is made with it only where it
is `false`.

| Option | Admits | Where a case does not set it | Constraint |
|---|---|---|---|
| `min_length` | at least this many octets, 0 to 128 MiB | any number | `min_length` |
| `max_length` | at most this many octets, 0 to 128 MiB | 16 MiB, or 128 MiB where `length` is set | `max_length` |
| `length` | exactly this many octets, 0 to 128 MiB | any number | `length` |
| `allow_missing_padding` | in base64 and base64url, a last quantum whose padding is absent or short; in base32 and base16, set, nothing, and no parser is made | off | none: a text it does not admit is a syntax refusal |

16 MiB is 16,777,216 octets, and 128 MiB is 134,217,728. The default and the upper bound are the
library's own and no standard's: RFC 4648 bounds no text. A read of a range holds the range's text
alone. A write is held to the same options, with the same default and upper bound, so a format
writes no text that its own read refuses (A write).

**The number is counted from the size of the text**: its code points, or the characters of octets as
The formats counts them, less the `=` that end it, up to two in base64 and base64url, six in base32
and none in base16; that many characters of 6, 6, 5 and 4 bits hold the whole octets counted. The
number is counted from the text's code points, as every length of an ltr8 library is that no
standard states otherwise, and it is a number of octets, the unit the options count. For a text of
the format it is the number of octets read. For any other it decides alone whether the options or
the form refuse the text: `TW$=` counts two, and is refused for its `$` where `length` is 2 and for
its length where `length` is 3. Every read counts the same, one of octets included.

**The count.** A refusal for one of the three holds `count`, in octets, as the option counts. Of a
read it is the number counted from the size of the text: for a text of the format, the octets read,
and for any other, the octets its size holds, so `TW$=` under a `length` of 3 is refused for
`length` with a count of 2. Of a write it is the number of octets given, which is the number the
text it would write holds by its size. It is never the text's code points, its octets of UTF-8 or
its UTF-16 units. The base64 text of `TW`, U+1F600 and `=` is 4 code points, 7 octets of UTF-8 and 5
UTF-16 units, and its size holds 2 octets: under a `max_length` of 1 it is refused for
`max_length` with a count of 2, and under a `length` of 2 the option keeps it, and it is refused for
`CHARACTER` at 2. The options are judged first, and of the octets its code points count, so a text
beyond ASCII is refused for an option it breaks, with that count, and for its character where it
breaks none. The groups `choice-length-limit.<format>.count` hold such a text in each format.

Where `length` is set and `max_length` is not, the maximum is 128 MiB, the most any option admits,
and it is judged as any maximum is (ltr8-io/ltr8-bytes#58). So a parser's maximum is always a
figure, and a refusal for `max_length` is handed it as its bound.

Where the number breaks more than one option, the constraint named is the first of `min_length`,
`max_length`, `length`. So under a `length` of 10 and no `max_length`, a text of 134,217,728 octets
is refused for `length`, with 10 as its bound, and one of 134,217,729 for `max_length`, with
134,217,728 as its bound, each with its number of octets as its count. A write is judged in the same
order. A parser is not built, and the case is `{"options": true}`, where an
option is negative or above 128 MiB, `min_length` is above `max_length`, set or not, or `length` is
outside them: options that admit nothing. A `max_length` of 0 admits the empty text.

A `length` needs no `max_length` beside it: it is a choice of one size, and a `min_length` is not.
Beside a `length` the maximum is 128 MiB, which no `length` is above. So a `length` of 20 MiB makes
a parser, and a `min_length` of 20 MiB makes one only with a `max_length` or a `length` of as much.

No case holds a text or a value of 16 MiB or more. A case's text is its `input` or its `octets`, and
its value its `value`, each written out whole, and the case format has no text or value that a
reader makes. The suite states the two sizes by the options that make a parser and those that make
none, and by the writes under them (`choice-length-limit.<format>.write-bounds`). The maximum beside
a `length` makes no parser, and refuses no options, that the `length` alone does not, since a
`length` is 128 MiB at most and the `min_length` at least, and no case asks what a parser was made
of. So no case tells that maximum from none: every text and every value the suite holds under a
`length` and no `max_length` is far short of 128 MiB, and is answered as it would be with no
maximum. That a read refuses a text past a maximum, and a write as many octets, is held by each
port's own tests, which make the text and the octets, and hold each refusal to its bound and its
count:

- with no option, 16,777,216 octets, read and written, and 16,777,217, refused for `max_length`
  with 16,777,216 as its bound and 16,777,217 as its count;
- with a `max_length` of 134,217,728, that many octets, read and written, and one more, refused for
  `max_length` with 134,217,728 as its bound and 134,217,729 as its count;
- with a `length` below 134,217,728 and no `max_length`, 134,217,728 octets, refused for `length`
  with the `length` as its bound, and 134,217,729, refused for `max_length` with 134,217,728 as its
  bound, each read and written, with its number of octets as its count.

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

## A write

A `value` case writes its octets through every write of the parser made with its `options`, or
with none. It answers `written`, the text, or a refusal for one of the three options of length,
with its `count`, the number of octets given. A write gives no other refusal: every sequence of
octets has a text in each format (The writer's reasons), and `allow_missing_padding` refuses no
value.

A write is judged as the read of the text it would write, by the contract's rule of a write. That
text holds by its size exactly the octets given, so a write is refused where the same options
refuse that many octets, for the first of `min_length`, `max_length` and `length` they break, with
the octets as its `count`. Each bound is the read's: `max_length` is 16 MiB where it is unset, and
128 MiB where `length` is set and it is not. A write of more than 128 MiB of octets is refused for
`max_length` under every option. So a format writes no text its own read refuses, and its read
gives back every text it writes as the octets written.

Each option of length counts the value, so none judges a write's spelling: the value read is the
value written, and the text written holds the same octets, however it was spelt where it was read.
No case is a spelling out of bounds of the contract, and this README has no section of the bounds
of a run of digits, since no option bounds one. A value read and refused for an option of length,
written again under all the case's options, is refused for the same option with the case's count,
by the contract's rule; `write_cases.py` holds it of every such case, and no such value comes near
a default length. A text that is not of the format, refused for an option of length, gives no
value, and no write is asked of it.

Under `allow_missing_padding` a write pads as without it, and writes the same text with the option
unset, set or `false` (Missing padding). The contract's write of a text appends the text as given
where the read reads it, and refuses it as the read does: for the same reason at the same index,
or for the same option with the same count, the octets its size holds.

The `writing` family holds the writes under each option of length, at each bound and either side,
together and in their order, and under no option; `choice-length-limit` the writes under the
default and the upper bound; `missing-padding` and `choice-missing-padding` the writes with the
option unset and set, under the same ids, and with it `false`.

## The writer's reasons

No format of this library has a writer's reason.

Every sequence of octets, of any length and any value, has a text in each of the four formats, so no
value is one that a format cannot spell. A write of more octets than the format's `max_length`
admits, 134,217,728 at most, is refused for `max_length`, the constraint a read of its text is
refused for, and not for a writer's reason. The suite states that refusal under a `max_length` a
case sets, with its count (A write). At the default and at the upper bound it is each port's own to
test, since no file of the suite holds such a value (The options). A read refuses a text past its
maximum before it makes the octets, and a write refuses octets past it before it makes any text. A
value a host cannot make, as more octets than its type for octets holds, is refused where it is
made, by the host, before a write is asked of it: it is no question of the suite.

## The writer's options

No option of this library is a writer's.

At version 2 of the case format the suite stated no write of a value, and this README listed no
option as a writer's. A write takes every option of its format (The options, A write), and a `value`
case holding any option marks `write_options` (The capabilities). A port whose write takes no
options skips those cases, and asks the `value` cases of no option.

## Missing padding

`allow_missing_padding` is an option of the parser of base64 and base64url, a boolean, and off where
a case does not set it. A parser of base32 or base16 is not made with it set, and the case is
`{"options": true}`; with it `false` the parser is made as without it, since a host whose options
are one type, as the TypeScript's object and the Go's `Options` are, cannot tell `false` from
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
Writing is unchanged: a write pads always, and writes under the option the text it writes without
it, refused for the same option of length with the same count (A write). The groups
`missing-padding.<format>.write` and `choice-missing-padding.<format>.write` hold the same writes
under the same ids, with the option unset and set, and `choice-missing-padding.<format>.write-off`
writes with it `false`, in each format.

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
| `octets` | 859 | its reads take a string, and none takes octets |
| `lone_surrogates` | 64 | its string cannot hold a lone surrogate, or is octets |
| `write_options` | 508 | its write takes no options |
| `write_reasons` | 252 | its write's refusal carries no constraint as data |
| `count` | 940 | its refusal for a length carries no count |
| `allow_missing_padding` | 985 | its parser of base64 and base64url has no option `allow_missing_padding` |

`allow_missing_padding` is this hub's own: it marks a case whose `options` name
`allow_missing_padding`, set or `false`, every case of `choice-missing-padding`, of base32 and
base16 among them. Forty of them hold `octets` as well, so a port that lacks both skips 1,804
cases, not 1,844: the counts of the table are each capability's own.

`write_options` marks a `value` case that holds any option, since no option is a writer's (The
writer's options). `write_reasons` and `count` are capabilities of an answer, which skip no case:
`write_reasons` marks a `value` case that is refused, and a port that declares it holds every
refused write to the verdict alone; `count` marks a refusal that holds `count`, and a port that
declares it compares no count. No format has a writer's reason, so no reason is a capability.

## The limits

A limit is a refusal that no option moves, by the owner's rule of 2026-12-16
(ltr8-io-standards `docs/limits.md`): its receiver must store the value another way, or use
another reader. A case refused for a limit states its refusal as any other, and a reader maps
this list onto its port's kind of refusal.

No refusal of this library is a limit.

`max_length` is a constraint, which a caller raises up to its ceiling. A text over a
`max_length` at its ceiling can be moved no further, and neither can a write of as many octets.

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
| base16 is written in lower case, where section 8's table writes upper case and section 8 calls the encoding case-insensitive | this README, The formats | `rfc-vectors.base16.3`, `rfc-vectors.base16.4`, `rfc-vectors.base16.5`, `rfc-vectors.base16.6`, `rfc-vectors.base16.7`, `alphabets.base16.in.11`, `alphabets.base16.in.12`, `alphabets.base16.in.13`, `alphabets.base16.in.14`, `alphabets.base16.in.15`, `alphabets.base16.in.16`, `alphabets.base16.in.17`, `alphabets.base16.in.18`, `alphabets.base16.in.19`, `alphabets.base16.in.20`, `alphabets.base16.in.21`, `alphabets.base16.in.22`, `alphabets.base16.last.4`, `alphabets.base16.last.5`, `alphabets.base16.last.6`, `lengths.base16.3`, `lengths.base16.5`, `lengths.base16.7`, `octets.base16.one.11`, `octets.base16.one.12`, `octets.base16.one.13`, `octets.base16.one.14`, `octets.base16.one.15`, `octets.base16.one.16`, `octets.base16.one.27`, `octets.base16.one.28`, `octets.base16.one.29`, `octets.base16.one.30`, `octets.base16.one.31`, `octets.base16.one.32`, `octets.base16.one.43`, `octets.base16.one.44`, `octets.base16.one.45`, `octets.base16.one.46`, `octets.base16.one.47`, `octets.base16.one.48`, `octets.base16.one.59`, `octets.base16.one.60`, `octets.base16.one.61`, `octets.base16.one.62`, `octets.base16.one.63`, `octets.base16.one.64`, `octets.base16.one.75`, `octets.base16.one.76`, `octets.base16.one.77`, `octets.base16.one.78`, `octets.base16.one.79`, `octets.base16.one.80`, `octets.base16.one.91`, `octets.base16.one.92`, `octets.base16.one.93`, `octets.base16.one.94`, `octets.base16.one.95`, `octets.base16.one.96`, `octets.base16.one.107`, `octets.base16.one.108`, `octets.base16.one.109`, `octets.base16.one.110`, `octets.base16.one.111`, `octets.base16.one.112`, `octets.base16.one.123`, `octets.base16.one.124`, `octets.base16.one.125`, `octets.base16.one.126`, `octets.base16.one.127`, `octets.base16.one.128`, `octets.base16.one.139`, `octets.base16.one.140`, `octets.base16.one.141`, `octets.base16.one.142`, `octets.base16.one.143`, `octets.base16.one.144`, `octets.base16.one.155`, `octets.base16.one.156`, `octets.base16.one.157`, `octets.base16.one.158`, `octets.base16.one.159`, `octets.base16.one.160`, `octets.base16.one.161`, `octets.base16.one.162`, `octets.base16.one.163`, `octets.base16.one.164`, `octets.base16.one.165`, `octets.base16.one.166`, `octets.base16.one.167`, `octets.base16.one.168`, `octets.base16.one.169`, `octets.base16.one.170`, `octets.base16.one.171`, `octets.base16.one.172`, `octets.base16.one.173`, `octets.base16.one.174`, `octets.base16.one.175`, `octets.base16.one.176`, `octets.base16.one.177`, `octets.base16.one.178`, `octets.base16.one.179`, `octets.base16.one.180`, `octets.base16.one.181`, `octets.base16.one.182`, `octets.base16.one.183`, `octets.base16.one.184`, `octets.base16.one.185`, `octets.base16.one.186`, `octets.base16.one.187`, `octets.base16.one.188`, `octets.base16.one.189`, `octets.base16.one.190`, `octets.base16.one.191`, `octets.base16.one.192`, `octets.base16.one.193`, `octets.base16.one.194`, `octets.base16.one.195`, `octets.base16.one.196`, `octets.base16.one.197`, `octets.base16.one.198`, `octets.base16.one.199`, `octets.base16.one.200`, `octets.base16.one.201`, `octets.base16.one.202`, `octets.base16.one.203`, `octets.base16.one.204`, `octets.base16.one.205`, `octets.base16.one.206`, `octets.base16.one.207`, `octets.base16.one.208`, `octets.base16.one.209`, `octets.base16.one.210`, `octets.base16.one.211`, `octets.base16.one.212`, `octets.base16.one.213`, `octets.base16.one.214`, `octets.base16.one.215`, `octets.base16.one.216`, `octets.base16.one.217`, `octets.base16.one.218`, `octets.base16.one.219`, `octets.base16.one.220`, `octets.base16.one.221`, `octets.base16.one.222`, `octets.base16.one.223`, `octets.base16.one.224`, `octets.base16.one.225`, `octets.base16.one.226`, `octets.base16.one.227`, `octets.base16.one.228`, `octets.base16.one.229`, `octets.base16.one.230`, `octets.base16.one.231`, `octets.base16.one.232`, `octets.base16.one.233`, `octets.base16.one.234`, `octets.base16.one.235`, `octets.base16.one.236`, `octets.base16.one.237`, `octets.base16.one.238`, `octets.base16.one.239`, `octets.base16.one.240`, `octets.base16.one.241`, `octets.base16.one.242`, `octets.base16.one.243`, `octets.base16.one.244`, `octets.base16.one.245`, `octets.base16.one.246`, `octets.base16.one.247`, `octets.base16.one.248`, `octets.base16.one.249`, `octets.base16.one.250`, `octets.base16.one.251`, `octets.base16.one.252`, `octets.base16.one.253`, `octets.base16.one.254`, `octets.base16.one.255`, `octets.base16.one.256`, `octets.base16.length.2`, `octets.base16.length.3`, `octets.base16.length.5`, `octets.base16.length.6`, `octets.base16.length.7`, `octets.base16.length.8`, `octets.base16.length.9`, `octets.base16.length.10`, `octets.base16.length.11`, `octets.base16.length.12`, `octets.base16.length.13`, `octets.base16.length.14`, `octets.base16.length.15`, `octets.base16.length.16`, `octets.base16.length.17`, `octets.base16.length.18`, `octets.base16.length.19`, `octets.base16.length.20`, `octets.base16.length.21`, `octets.base16.run.2`, `octets.base16.upper.2`, `octets.base16.run.3`, `octets.base16.upper.3`, `octets.base16.run.4`, `octets.base16.upper.4`, `octets.base16.mixed.1`, `octets.base16.mixed.2`, `octets.base16.mixed.3`, `octets.base16.mixed.4`, `options.base16.12`, `options.base16.14`, `options.base16.17`, `options.base16.18`, `options.base16.19`, `options.base16.24`, `options.base16.25`, `options.base16.27`, `options.base16.28`, `options.base16.29`, `options.base16.33`, `options.base16.34`, `options.base16.35`, `options.base16.38`, `options.base16.39`, `module-tables.base16.8`, `sampled.base16.9`, `sampled.base16.11`, `sampled.base16.12`, `sampled.base16.18`, `sampled.base16.19`, `sampled.base16.32`, `sampled.base16.34`, `sampled.base16.36`, `sampled.base16.40`, `sampled.base16.41`, `sampled.base16.42`, `sampled.base16.43`, `sampled.base16.45`, `sampled.base16.51`, `sampled.base16.52`, `sampled.base16.56`, `sampled.base16.57`, `sampled.base16.59`, `sampled.base16.62`, `sampled.base16.66`, `sampled.base16.76`, `sampled.base16.89`, `sampled.base16.94`, `sampled.base16.98`, `sampled.base16.99`, `sampled.base16.103`, `sampled.base16.107`, `sampled.base16.111`, `sampled.base16.118`, `sampled.base16.119`, `sampled.base16.127`, `sampled.base16.128`, `sampled.base16.131`, `sampled.base16.132`, `sampled.base16.139`, `sampled.base16.142`, `sampled.base16.145`, `choice-length-limit.base16.malformed.3`, `choice-length-limit.base16.bounds.2`, `choice-length-limit.base16.bounds.3`, `choice-length-limit.base16.write-bounds.2`, `choice-length-limit.base16.write-bounds.3`, `choice-missing-padding.base16.off.2`, `choice-missing-padding.base16.write-off.1`, `choice-missing-padding.base16.write-off.2`, `writing.base16.plain.3`, `writing.base16.plain.4`, `writing.base16.plain.5`, `writing.base16.plain.6`, `writing.base16.plain.7`, `writing.base16.plain.8`, `writing.base16.plain.9`, `writing.base16.plain.10`, `writing.base16.plain.11`, `writing.base16.bounds.18`, `writing.base16.bounds.20`, `writing.base16.bounds.21`, `writing.base16.bounds.22`, `writing.base16.bounds.24`, `writing.base16.bounds.25`, `writing.base16.bounds.28`, `writing.base16.bounds.30`, `writing.base16.bounds.31`, `writing.base16.bounds.32`, `writing.base16.bounds.34`, `writing.base16.bounds.35`, `writing.base16.bounds.38`, `writing.base16.bounds.40`, `writing.base16.bounds.41`, `writing.base16.bounds.42`, `writing.base16.bounds.44`, `writing.base16.bounds.45`, `writing.base16.bounds.48`, `writing.base16.bounds.50`, `writing.base16.bounds.51`, `writing.base16.bounds.52`, `writing.base16.bounds.54`, `writing.base16.bounds.55`, `writing.base16.bounds.58`, `writing.base16.bounds.60`, `writing.base16.bounds.61`, `writing.base16.bounds.62`, `writing.base16.bounds.64`, `writing.base16.bounds.65`, `writing.base16.long.1`, `writing.base16.long.4`, `writing.base16.long.6`, `writing.base16.long.9`, `writing.base16.long.11`, `writing.base16.long.14` |
| Bits beyond the last octet in a final character need not be zero, where RFC 4648 section 3.5 lets a decoder refuse them | this README, The formats; `choice-trailing-bits` holds the rest | `padding.base64.last.9`, `padding.base64.after.9`, `padding.base64.last.10`, `padding.base64.after.10`, `padding.base64url.last.9`, `padding.base64url.after.9`, `padding.base64url.last.10`, `padding.base64url.after.10`, `padding.base32.run.2`, `padding.base32.run-after.2`, `padding.base32.run.5`, `padding.base32.run-after.5`, `padding.base32.run.7`, `padding.base32.run-after.7`, `padding.base32.runs.3`, `padding.base32.runs.14`, `padding.base32.runs.17`, `module-tables.base64.20`, `module-tables.base64.21`, `module-tables.base32.13`, `sampled.base64.22`, `sampled.base64.24`, `sampled.base64.30`, `sampled.base64.33`, `sampled.base64.61`, `sampled.base64.69`, `sampled.base64.73`, `sampled.base64.82`, `sampled.base64.117`, `sampled.base64.121`, `sampled.base64.129`, `sampled.base64.132`, `sampled.base64url.16`, `sampled.base64url.35`, `sampled.base64url.61`, `sampled.base64url.73`, `sampled.base64url.91`, `sampled.base64url.94`, `sampled.base64url.104`, `sampled.base64url.122`, `sampled.base64url.132`, `sampled.base64url.140`, `sampled.base64url.149`, `sampled.base64url.150`, `sampled.base32.53`, `sampled.base32.60`, `missing-padding.base64.last.23`, `missing-padding.base64.last.25`, `missing-padding.base64.last.48`, `missing-padding.base64.last.50`, `missing-padding.base64.last.73`, `missing-padding.base64.last.75`, `missing-padding.base64.last.98`, `missing-padding.base64.last.100`, `missing-padding.base64.last.123`, `missing-padding.base64.last.125`, `missing-padding.base64url.last.23`, `missing-padding.base64url.last.25`, `missing-padding.base64url.last.48`, `missing-padding.base64url.last.50`, `missing-padding.base64url.last.73`, `missing-padding.base64url.last.75`, `missing-padding.base64url.last.98`, `missing-padding.base64url.last.100`, `missing-padding.base64url.last.123`, `missing-padding.base64url.last.125`, `choice-missing-padding.base64.last.21`, `choice-missing-padding.base64.last.22`, `choice-missing-padding.base64.last.23`, `choice-missing-padding.base64.last.24`, `choice-missing-padding.base64.last.25`, `choice-missing-padding.base64.last.46`, `choice-missing-padding.base64.last.47`, `choice-missing-padding.base64.last.48`, `choice-missing-padding.base64.last.49`, `choice-missing-padding.base64.last.50`, `choice-missing-padding.base64.last.71`, `choice-missing-padding.base64.last.72`, `choice-missing-padding.base64.last.73`, `choice-missing-padding.base64.last.74`, `choice-missing-padding.base64.last.75`, `choice-missing-padding.base64.last.96`, `choice-missing-padding.base64.last.97`, `choice-missing-padding.base64.last.98`, `choice-missing-padding.base64.last.99`, `choice-missing-padding.base64.last.100`, `choice-missing-padding.base64.last.121`, `choice-missing-padding.base64.last.122`, `choice-missing-padding.base64.last.123`, `choice-missing-padding.base64.last.124`, `choice-missing-padding.base64.last.125`, `choice-missing-padding.base64.within.1`, `choice-missing-padding.base64.within.13`, `choice-missing-padding.base64.within.17`, `choice-missing-padding.base64.within.34`, `choice-missing-padding.base64.within.35`, `choice-missing-padding.base64.issue.10`, `choice-missing-padding.base64url.last.21`, `choice-missing-padding.base64url.last.22`, `choice-missing-padding.base64url.last.23`, `choice-missing-padding.base64url.last.24`, `choice-missing-padding.base64url.last.25`, `choice-missing-padding.base64url.last.46`, `choice-missing-padding.base64url.last.47`, `choice-missing-padding.base64url.last.48`, `choice-missing-padding.base64url.last.49`, `choice-missing-padding.base64url.last.50`, `choice-missing-padding.base64url.last.71`, `choice-missing-padding.base64url.last.72`, `choice-missing-padding.base64url.last.73`, `choice-missing-padding.base64url.last.74`, `choice-missing-padding.base64url.last.75`, `choice-missing-padding.base64url.last.96`, `choice-missing-padding.base64url.last.97`, `choice-missing-padding.base64url.last.98`, `choice-missing-padding.base64url.last.99`, `choice-missing-padding.base64url.last.100`, `choice-missing-padding.base64url.last.121`, `choice-missing-padding.base64url.last.122`, `choice-missing-padding.base64url.last.123`, `choice-missing-padding.base64url.last.124`, `choice-missing-padding.base64url.last.125`, `choice-missing-padding.base64url.within.1`, `choice-missing-padding.base64url.within.13`, `choice-missing-padding.base64url.within.17`, `choice-missing-padding.base64url.within.34`, `choice-missing-padding.base64url.within.35`, `choice-missing-padding.base64url.issue.10` |
| Under `allow_missing_padding` what the option does not admit stays refused: a last quantum of one character, with or without `=`; more `=` than complete the quantum; a `=` that begins a quantum or follows its first character; a character after the padding; the alphabets, as with it off; and bits beyond the last octet are read as with it off. The row marks every case answered by an item the point lists: each refused for `LENGTH`, `PADDING` or `TRAILING`, each accepted with bits beyond the last octet set, and each whose answer differs where the other alphabet's two characters are read as this one's | ltr8-io/ltr8-bytes#55, point 2, proposed | `choice-missing-padding.base64.last.2`, `choice-missing-padding.base64.last.3`, `choice-missing-padding.base64.last.4`, `choice-missing-padding.base64.last.5`, `choice-missing-padding.base64.last.6`, `choice-missing-padding.base64.last.7`, `choice-missing-padding.base64.last.8`, `choice-missing-padding.base64.last.12`, `choice-missing-padding.base64.last.15`, `choice-missing-padding.base64.last.16`, `choice-missing-padding.base64.last.18`, `choice-missing-padding.base64.last.19`, `choice-missing-padding.base64.last.20`, `choice-missing-padding.base64.last.21`, `choice-missing-padding.base64.last.22`, `choice-missing-padding.base64.last.23`, `choice-missing-padding.base64.last.24`, `choice-missing-padding.base64.last.25`, `choice-missing-padding.base64.last.27`, `choice-missing-padding.base64.last.28`, `choice-missing-padding.base64.last.29`, `choice-missing-padding.base64.last.30`, `choice-missing-padding.base64.last.31`, `choice-missing-padding.base64.last.32`, `choice-missing-padding.base64.last.33`, `choice-missing-padding.base64.last.37`, `choice-missing-padding.base64.last.40`, `choice-missing-padding.base64.last.41`, `choice-missing-padding.base64.last.43`, `choice-missing-padding.base64.last.44`, `choice-missing-padding.base64.last.45`, `choice-missing-padding.base64.last.46`, `choice-missing-padding.base64.last.47`, `choice-missing-padding.base64.last.48`, `choice-missing-padding.base64.last.49`, `choice-missing-padding.base64.last.50`, `choice-missing-padding.base64.last.52`, `choice-missing-padding.base64.last.53`, `choice-missing-padding.base64.last.54`, `choice-missing-padding.base64.last.55`, `choice-missing-padding.base64.last.56`, `choice-missing-padding.base64.last.57`, `choice-missing-padding.base64.last.58`, `choice-missing-padding.base64.last.62`, `choice-missing-padding.base64.last.65`, `choice-missing-padding.base64.last.66`, `choice-missing-padding.base64.last.68`, `choice-missing-padding.base64.last.69`, `choice-missing-padding.base64.last.70`, `choice-missing-padding.base64.last.71`, `choice-missing-padding.base64.last.72`, `choice-missing-padding.base64.last.73`, `choice-missing-padding.base64.last.74`, `choice-missing-padding.base64.last.75`, `choice-missing-padding.base64.last.77`, `choice-missing-padding.base64.last.78`, `choice-missing-padding.base64.last.79`, `choice-missing-padding.base64.last.80`, `choice-missing-padding.base64.last.81`, `choice-missing-padding.base64.last.82`, `choice-missing-padding.base64.last.83`, `choice-missing-padding.base64.last.87`, `choice-missing-padding.base64.last.90`, `choice-missing-padding.base64.last.91`, `choice-missing-padding.base64.last.93`, `choice-missing-padding.base64.last.94`, `choice-missing-padding.base64.last.95`, `choice-missing-padding.base64.last.96`, `choice-missing-padding.base64.last.97`, `choice-missing-padding.base64.last.98`, `choice-missing-padding.base64.last.99`, `choice-missing-padding.base64.last.100`, `choice-missing-padding.base64.last.102`, `choice-missing-padding.base64.last.103`, `choice-missing-padding.base64.last.104`, `choice-missing-padding.base64.last.105`, `choice-missing-padding.base64.last.106`, `choice-missing-padding.base64.last.107`, `choice-missing-padding.base64.last.108`, `choice-missing-padding.base64.last.112`, `choice-missing-padding.base64.last.115`, `choice-missing-padding.base64.last.116`, `choice-missing-padding.base64.last.118`, `choice-missing-padding.base64.last.119`, `choice-missing-padding.base64.last.120`, `choice-missing-padding.base64.last.121`, `choice-missing-padding.base64.last.122`, `choice-missing-padding.base64.last.123`, `choice-missing-padding.base64.last.124`, `choice-missing-padding.base64.last.125`, `choice-missing-padding.base64.runs.1`, `choice-missing-padding.base64.runs.2`, `choice-missing-padding.base64.runs.3`, `choice-missing-padding.base64.runs.4`, `choice-missing-padding.base64.runs.5`, `choice-missing-padding.base64.runs.6`, `choice-missing-padding.base64.runs.7`, `choice-missing-padding.base64.runs.8`, `choice-missing-padding.base64.runs.9`, `choice-missing-padding.base64.runs.10`, `choice-missing-padding.base64.runs.11`, `choice-missing-padding.base64.runs.12`, `choice-missing-padding.base64.runs.13`, `choice-missing-padding.base64.runs.14`, `choice-missing-padding.base64.runs.15`, `choice-missing-padding.base64.within.1`, `choice-missing-padding.base64.within.5`, `choice-missing-padding.base64.within.6`, `choice-missing-padding.base64.within.7`, `choice-missing-padding.base64.within.8`, `choice-missing-padding.base64.within.9`, `choice-missing-padding.base64.within.10`, `choice-missing-padding.base64.within.11`, `choice-missing-padding.base64.within.12`, `choice-missing-padding.base64.within.13`, `choice-missing-padding.base64.within.15`, `choice-missing-padding.base64.within.16`, `choice-missing-padding.base64.within.17`, `choice-missing-padding.base64.within.19`, `choice-missing-padding.base64.within.20`, `choice-missing-padding.base64.within.21`, `choice-missing-padding.base64.within.22`, `choice-missing-padding.base64.within.23`, `choice-missing-padding.base64.within.25`, `choice-missing-padding.base64.within.26`, `choice-missing-padding.base64.within.27`, `choice-missing-padding.base64.within.28`, `choice-missing-padding.base64.within.29`, `choice-missing-padding.base64.within.30`, `choice-missing-padding.base64.within.32`, `choice-missing-padding.base64.within.33`, `choice-missing-padding.base64.within.34`, `choice-missing-padding.base64.within.35`, `choice-missing-padding.base64.within.37`, `choice-missing-padding.base64.within.38`, `choice-missing-padding.base64.within.39`, `choice-missing-padding.base64.within.40`, `choice-missing-padding.base64.within.41`, `choice-missing-padding.base64.within.42`, `choice-missing-padding.base64.within.43`, `choice-missing-padding.base64.within.44`, `choice-missing-padding.base64.within.45`, `choice-missing-padding.base64.within.46`, `choice-missing-padding.base64.within.47`, `choice-missing-padding.base64.within.48`, `choice-missing-padding.base64.character.22`, `choice-missing-padding.base64.character.37`, `choice-missing-padding.base64.character.38`, `choice-missing-padding.base64.character.39`, `choice-missing-padding.base64.character.40`, `choice-missing-padding.base64.character.41`, `choice-missing-padding.base64.other.1`, `choice-missing-padding.base64.other.2`, `choice-missing-padding.base64.other.3`, `choice-missing-padding.base64.other.4`, `choice-missing-padding.base64.other.5`, `choice-missing-padding.base64.other.6`, `choice-missing-padding.base64.other.16`, `choice-missing-padding.base64.other.17`, `choice-missing-padding.base64.other.18`, `choice-missing-padding.base64.other.19`, `choice-missing-padding.base64.other.20`, `choice-missing-padding.base64.other.21`, `choice-missing-padding.base64.other.22`, `choice-missing-padding.base64.other.23`, `choice-missing-padding.base64.other.27`, `choice-missing-padding.base64.other.31`, `choice-missing-padding.base64.other.35`, `choice-missing-padding.base64.long.4`, `choice-missing-padding.base64.long.5`, `choice-missing-padding.base64.long.11`, `choice-missing-padding.base64.long.12`, `choice-missing-padding.base64.long.14`, `choice-missing-padding.base64.long.18`, `choice-missing-padding.base64.long.19`, `choice-missing-padding.base64.long.21`, `choice-missing-padding.base64.long.25`, `choice-missing-padding.base64.long.26`, `choice-missing-padding.base64.long.32`, `choice-missing-padding.base64.long.33`, `choice-missing-padding.base64.long.35`, `choice-missing-padding.base64.long.39`, `choice-missing-padding.base64.long.40`, `choice-missing-padding.base64.long.42`, `choice-missing-padding.base64.long.46`, `choice-missing-padding.base64.long.47`, `choice-missing-padding.base64.long.53`, `choice-missing-padding.base64.long.54`, `choice-missing-padding.base64.long.56`, `choice-missing-padding.base64.long.60`, `choice-missing-padding.base64.long.61`, `choice-missing-padding.base64.long.63`, `choice-missing-padding.base64.long.67`, `choice-missing-padding.base64.long.68`, `choice-missing-padding.base64.long.74`, `choice-missing-padding.base64.long.75`, `choice-missing-padding.base64.long.77`, `choice-missing-padding.base64.long.81`, `choice-missing-padding.base64.long.82`, `choice-missing-padding.base64.long.84`, `choice-missing-padding.base64.sized.25`, `choice-missing-padding.base64.sized.28`, `choice-missing-padding.base64.sized.29`, `choice-missing-padding.base64.sized.32`, `choice-missing-padding.base64.sized.34`, `choice-missing-padding.base64.sized.37`, `choice-missing-padding.base64.sized.39`, `choice-missing-padding.base64.sized.42`, `choice-missing-padding.base64.sized.49`, `choice-missing-padding.base64.sized.52`, `choice-missing-padding.base64.issue.4`, `choice-missing-padding.base64.issue.5`, `choice-missing-padding.base64.issue.6`, `choice-missing-padding.base64.issue.7`, `choice-missing-padding.base64.issue.8`, `choice-missing-padding.base64.issue.10`, `choice-missing-padding.base64.rfc.1`, `choice-missing-padding.base64.rfc.5`, `choice-missing-padding.base64.octets.5`, `choice-missing-padding.base64.octets.8`, `choice-missing-padding.base64.octets.10`, `choice-missing-padding.base64.octets.11`, `choice-missing-padding.base64.octets.13`, `choice-missing-padding.base64.octets.14`, `choice-missing-padding.base64url.last.2`, `choice-missing-padding.base64url.last.3`, `choice-missing-padding.base64url.last.4`, `choice-missing-padding.base64url.last.5`, `choice-missing-padding.base64url.last.6`, `choice-missing-padding.base64url.last.7`, `choice-missing-padding.base64url.last.8`, `choice-missing-padding.base64url.last.12`, `choice-missing-padding.base64url.last.15`, `choice-missing-padding.base64url.last.16`, `choice-missing-padding.base64url.last.18`, `choice-missing-padding.base64url.last.19`, `choice-missing-padding.base64url.last.20`, `choice-missing-padding.base64url.last.21`, `choice-missing-padding.base64url.last.22`, `choice-missing-padding.base64url.last.23`, `choice-missing-padding.base64url.last.24`, `choice-missing-padding.base64url.last.25`, `choice-missing-padding.base64url.last.27`, `choice-missing-padding.base64url.last.28`, `choice-missing-padding.base64url.last.29`, `choice-missing-padding.base64url.last.30`, `choice-missing-padding.base64url.last.31`, `choice-missing-padding.base64url.last.32`, `choice-missing-padding.base64url.last.33`, `choice-missing-padding.base64url.last.37`, `choice-missing-padding.base64url.last.40`, `choice-missing-padding.base64url.last.41`, `choice-missing-padding.base64url.last.43`, `choice-missing-padding.base64url.last.44`, `choice-missing-padding.base64url.last.45`, `choice-missing-padding.base64url.last.46`, `choice-missing-padding.base64url.last.47`, `choice-missing-padding.base64url.last.48`, `choice-missing-padding.base64url.last.49`, `choice-missing-padding.base64url.last.50`, `choice-missing-padding.base64url.last.52`, `choice-missing-padding.base64url.last.53`, `choice-missing-padding.base64url.last.54`, `choice-missing-padding.base64url.last.55`, `choice-missing-padding.base64url.last.56`, `choice-missing-padding.base64url.last.57`, `choice-missing-padding.base64url.last.58`, `choice-missing-padding.base64url.last.62`, `choice-missing-padding.base64url.last.65`, `choice-missing-padding.base64url.last.66`, `choice-missing-padding.base64url.last.68`, `choice-missing-padding.base64url.last.69`, `choice-missing-padding.base64url.last.70`, `choice-missing-padding.base64url.last.71`, `choice-missing-padding.base64url.last.72`, `choice-missing-padding.base64url.last.73`, `choice-missing-padding.base64url.last.74`, `choice-missing-padding.base64url.last.75`, `choice-missing-padding.base64url.last.77`, `choice-missing-padding.base64url.last.78`, `choice-missing-padding.base64url.last.79`, `choice-missing-padding.base64url.last.80`, `choice-missing-padding.base64url.last.81`, `choice-missing-padding.base64url.last.82`, `choice-missing-padding.base64url.last.83`, `choice-missing-padding.base64url.last.87`, `choice-missing-padding.base64url.last.90`, `choice-missing-padding.base64url.last.91`, `choice-missing-padding.base64url.last.93`, `choice-missing-padding.base64url.last.94`, `choice-missing-padding.base64url.last.95`, `choice-missing-padding.base64url.last.96`, `choice-missing-padding.base64url.last.97`, `choice-missing-padding.base64url.last.98`, `choice-missing-padding.base64url.last.99`, `choice-missing-padding.base64url.last.100`, `choice-missing-padding.base64url.last.102`, `choice-missing-padding.base64url.last.103`, `choice-missing-padding.base64url.last.104`, `choice-missing-padding.base64url.last.105`, `choice-missing-padding.base64url.last.106`, `choice-missing-padding.base64url.last.107`, `choice-missing-padding.base64url.last.108`, `choice-missing-padding.base64url.last.112`, `choice-missing-padding.base64url.last.115`, `choice-missing-padding.base64url.last.116`, `choice-missing-padding.base64url.last.118`, `choice-missing-padding.base64url.last.119`, `choice-missing-padding.base64url.last.120`, `choice-missing-padding.base64url.last.121`, `choice-missing-padding.base64url.last.122`, `choice-missing-padding.base64url.last.123`, `choice-missing-padding.base64url.last.124`, `choice-missing-padding.base64url.last.125`, `choice-missing-padding.base64url.runs.1`, `choice-missing-padding.base64url.runs.2`, `choice-missing-padding.base64url.runs.3`, `choice-missing-padding.base64url.runs.4`, `choice-missing-padding.base64url.runs.5`, `choice-missing-padding.base64url.runs.6`, `choice-missing-padding.base64url.runs.7`, `choice-missing-padding.base64url.runs.8`, `choice-missing-padding.base64url.runs.9`, `choice-missing-padding.base64url.runs.10`, `choice-missing-padding.base64url.runs.11`, `choice-missing-padding.base64url.runs.12`, `choice-missing-padding.base64url.runs.13`, `choice-missing-padding.base64url.runs.14`, `choice-missing-padding.base64url.runs.15`, `choice-missing-padding.base64url.within.1`, `choice-missing-padding.base64url.within.5`, `choice-missing-padding.base64url.within.6`, `choice-missing-padding.base64url.within.7`, `choice-missing-padding.base64url.within.8`, `choice-missing-padding.base64url.within.9`, `choice-missing-padding.base64url.within.10`, `choice-missing-padding.base64url.within.11`, `choice-missing-padding.base64url.within.12`, `choice-missing-padding.base64url.within.13`, `choice-missing-padding.base64url.within.15`, `choice-missing-padding.base64url.within.16`, `choice-missing-padding.base64url.within.17`, `choice-missing-padding.base64url.within.19`, `choice-missing-padding.base64url.within.20`, `choice-missing-padding.base64url.within.21`, `choice-missing-padding.base64url.within.22`, `choice-missing-padding.base64url.within.23`, `choice-missing-padding.base64url.within.25`, `choice-missing-padding.base64url.within.26`, `choice-missing-padding.base64url.within.27`, `choice-missing-padding.base64url.within.28`, `choice-missing-padding.base64url.within.29`, `choice-missing-padding.base64url.within.30`, `choice-missing-padding.base64url.within.32`, `choice-missing-padding.base64url.within.33`, `choice-missing-padding.base64url.within.34`, `choice-missing-padding.base64url.within.35`, `choice-missing-padding.base64url.within.37`, `choice-missing-padding.base64url.within.38`, `choice-missing-padding.base64url.within.39`, `choice-missing-padding.base64url.within.40`, `choice-missing-padding.base64url.within.41`, `choice-missing-padding.base64url.within.42`, `choice-missing-padding.base64url.within.43`, `choice-missing-padding.base64url.within.44`, `choice-missing-padding.base64url.within.45`, `choice-missing-padding.base64url.within.46`, `choice-missing-padding.base64url.within.47`, `choice-missing-padding.base64url.within.48`, `choice-missing-padding.base64url.character.22`, `choice-missing-padding.base64url.character.37`, `choice-missing-padding.base64url.character.38`, `choice-missing-padding.base64url.character.39`, `choice-missing-padding.base64url.character.40`, `choice-missing-padding.base64url.character.41`, `choice-missing-padding.base64url.other.1`, `choice-missing-padding.base64url.other.2`, `choice-missing-padding.base64url.other.3`, `choice-missing-padding.base64url.other.4`, `choice-missing-padding.base64url.other.5`, `choice-missing-padding.base64url.other.6`, `choice-missing-padding.base64url.other.16`, `choice-missing-padding.base64url.other.17`, `choice-missing-padding.base64url.other.18`, `choice-missing-padding.base64url.other.19`, `choice-missing-padding.base64url.other.20`, `choice-missing-padding.base64url.other.21`, `choice-missing-padding.base64url.other.22`, `choice-missing-padding.base64url.other.23`, `choice-missing-padding.base64url.other.27`, `choice-missing-padding.base64url.other.31`, `choice-missing-padding.base64url.other.35`, `choice-missing-padding.base64url.long.4`, `choice-missing-padding.base64url.long.5`, `choice-missing-padding.base64url.long.11`, `choice-missing-padding.base64url.long.12`, `choice-missing-padding.base64url.long.14`, `choice-missing-padding.base64url.long.18`, `choice-missing-padding.base64url.long.19`, `choice-missing-padding.base64url.long.21`, `choice-missing-padding.base64url.long.25`, `choice-missing-padding.base64url.long.26`, `choice-missing-padding.base64url.long.32`, `choice-missing-padding.base64url.long.33`, `choice-missing-padding.base64url.long.35`, `choice-missing-padding.base64url.long.39`, `choice-missing-padding.base64url.long.40`, `choice-missing-padding.base64url.long.42`, `choice-missing-padding.base64url.long.46`, `choice-missing-padding.base64url.long.47`, `choice-missing-padding.base64url.long.53`, `choice-missing-padding.base64url.long.54`, `choice-missing-padding.base64url.long.56`, `choice-missing-padding.base64url.long.60`, `choice-missing-padding.base64url.long.61`, `choice-missing-padding.base64url.long.63`, `choice-missing-padding.base64url.long.67`, `choice-missing-padding.base64url.long.68`, `choice-missing-padding.base64url.long.74`, `choice-missing-padding.base64url.long.75`, `choice-missing-padding.base64url.long.77`, `choice-missing-padding.base64url.long.81`, `choice-missing-padding.base64url.long.82`, `choice-missing-padding.base64url.long.84`, `choice-missing-padding.base64url.sized.25`, `choice-missing-padding.base64url.sized.28`, `choice-missing-padding.base64url.sized.29`, `choice-missing-padding.base64url.sized.32`, `choice-missing-padding.base64url.sized.34`, `choice-missing-padding.base64url.sized.37`, `choice-missing-padding.base64url.sized.39`, `choice-missing-padding.base64url.sized.42`, `choice-missing-padding.base64url.sized.49`, `choice-missing-padding.base64url.sized.52`, `choice-missing-padding.base64url.issue.4`, `choice-missing-padding.base64url.issue.5`, `choice-missing-padding.base64url.issue.6`, `choice-missing-padding.base64url.issue.7`, `choice-missing-padding.base64url.issue.8`, `choice-missing-padding.base64url.issue.10`, `choice-missing-padding.base64url.rfc.2`, `choice-missing-padding.base64url.octets.5`, `choice-missing-padding.base64url.octets.8`, `choice-missing-padding.base64url.octets.10`, `choice-missing-padding.base64url.octets.11`, `choice-missing-padding.base64url.octets.13`, `choice-missing-padding.base64url.octets.14` |
| No reason is added. Under `allow_missing_padding`, `LENGTH` refuses a text whose last quantum is one character with no `=`, and names no position; `PADDING` and `TRAILING` are given where they are with it off. With it off, a text the option admits is refused for `LENGTH` with no index, where the family's rule asks of an option that changes what the grammar reads a syntax refusal with a reason and an index. The row marks every case answered by an item the point lists: each refused with the option set for one of those three reasons, and each refused for `LENGTH` without it whose text the option admits. Were every refusal of base64 and base64url for `LENGTH` given an index, 846 cases more would change, each found by its reason | ltr8-io/ltr8-bytes#55, point 3, proposed; the absent index awaits a ruling | `lengths.base64.3`, `lengths.base64.4`, `lengths.base64.7`, `lengths.base64.8`, `lengths.base64.11`, `lengths.base64.12`, `lengths.base64url.3`, `lengths.base64url.4`, `lengths.base64url.7`, `lengths.base64url.8`, `lengths.base64url.11`, `lengths.base64url.12`, `options.base64.form-next.4`, `options.base64.form-next.5`, `options.base64.form-next.6`, `module-tables.base64.1`, `module-tables.base64url.1`, `sampled.base64.3`, `sampled.base64.19`, `sampled.base64.72`, `sampled.base64.89`, `sampled.base64.94`, `sampled.base64.110`, `sampled.base64.134`, `sampled.base64url.14`, `sampled.base64url.51`, `sampled.base64url.62`, `sampled.base64url.77`, `sampled.base64url.82`, `sampled.base64url.96`, `sampled.base64url.97`, `sampled.base64url.101`, `sampled.base64url.110`, `missing-padding.base64.last.9`, `missing-padding.base64.last.10`, `missing-padding.base64.last.13`, `missing-padding.base64.last.21`, `missing-padding.base64.last.22`, `missing-padding.base64.last.24`, `missing-padding.base64.last.34`, `missing-padding.base64.last.35`, `missing-padding.base64.last.38`, `missing-padding.base64.last.46`, `missing-padding.base64.last.47`, `missing-padding.base64.last.49`, `missing-padding.base64.last.59`, `missing-padding.base64.last.60`, `missing-padding.base64.last.63`, `missing-padding.base64.last.71`, `missing-padding.base64.last.72`, `missing-padding.base64.last.74`, `missing-padding.base64.last.84`, `missing-padding.base64.last.85`, `missing-padding.base64.last.88`, `missing-padding.base64.last.96`, `missing-padding.base64.last.97`, `missing-padding.base64.last.99`, `missing-padding.base64.last.109`, `missing-padding.base64.last.110`, `missing-padding.base64.last.113`, `missing-padding.base64.last.121`, `missing-padding.base64.last.122`, `missing-padding.base64.last.124`, `missing-padding.base64.within.1`, `missing-padding.base64.within.2`, `missing-padding.base64.within.13`, `missing-padding.base64.within.17`, `missing-padding.base64.within.18`, `missing-padding.base64.within.34`, `missing-padding.base64.within.35`, `missing-padding.base64.long.1`, `missing-padding.base64.long.8`, `missing-padding.base64.long.15`, `missing-padding.base64.long.22`, `missing-padding.base64.long.29`, `missing-padding.base64.long.36`, `missing-padding.base64.long.43`, `missing-padding.base64.long.50`, `missing-padding.base64.long.57`, `missing-padding.base64.long.64`, `missing-padding.base64.long.71`, `missing-padding.base64.long.78`, `missing-padding.base64.sized.5`, `missing-padding.base64.sized.8`, `missing-padding.base64.sized.10`, `missing-padding.base64.sized.13`, `missing-padding.base64.sized.15`, `missing-padding.base64.sized.18`, `missing-padding.base64.sized.20`, `missing-padding.base64.sized.23`, `missing-padding.base64.sized.54`, `missing-padding.base64.sized.57`, `missing-padding.base64.sized.59`, `missing-padding.base64.sized.62`, `missing-padding.base64.issue.1`, `missing-padding.base64.issue.2`, `missing-padding.base64.issue.3`, `missing-padding.base64.issue.9`, `missing-padding.base64.issue.10`, `missing-padding.base64.rfc.2`, `missing-padding.base64.rfc.4`, `missing-padding.base64.rfc.7`, `missing-padding.base64url.last.9`, `missing-padding.base64url.last.10`, `missing-padding.base64url.last.13`, `missing-padding.base64url.last.21`, `missing-padding.base64url.last.22`, `missing-padding.base64url.last.24`, `missing-padding.base64url.last.34`, `missing-padding.base64url.last.35`, `missing-padding.base64url.last.38`, `missing-padding.base64url.last.46`, `missing-padding.base64url.last.47`, `missing-padding.base64url.last.49`, `missing-padding.base64url.last.59`, `missing-padding.base64url.last.60`, `missing-padding.base64url.last.63`, `missing-padding.base64url.last.71`, `missing-padding.base64url.last.72`, `missing-padding.base64url.last.74`, `missing-padding.base64url.last.84`, `missing-padding.base64url.last.85`, `missing-padding.base64url.last.88`, `missing-padding.base64url.last.96`, `missing-padding.base64url.last.97`, `missing-padding.base64url.last.99`, `missing-padding.base64url.last.109`, `missing-padding.base64url.last.110`, `missing-padding.base64url.last.113`, `missing-padding.base64url.last.121`, `missing-padding.base64url.last.122`, `missing-padding.base64url.last.124`, `missing-padding.base64url.within.1`, `missing-padding.base64url.within.2`, `missing-padding.base64url.within.13`, `missing-padding.base64url.within.17`, `missing-padding.base64url.within.18`, `missing-padding.base64url.within.34`, `missing-padding.base64url.within.35`, `missing-padding.base64url.long.1`, `missing-padding.base64url.long.8`, `missing-padding.base64url.long.15`, `missing-padding.base64url.long.22`, `missing-padding.base64url.long.29`, `missing-padding.base64url.long.36`, `missing-padding.base64url.long.43`, `missing-padding.base64url.long.50`, `missing-padding.base64url.long.57`, `missing-padding.base64url.long.64`, `missing-padding.base64url.long.71`, `missing-padding.base64url.long.78`, `missing-padding.base64url.sized.5`, `missing-padding.base64url.sized.8`, `missing-padding.base64url.sized.10`, `missing-padding.base64url.sized.13`, `missing-padding.base64url.sized.15`, `missing-padding.base64url.sized.18`, `missing-padding.base64url.sized.20`, `missing-padding.base64url.sized.23`, `missing-padding.base64url.sized.54`, `missing-padding.base64url.sized.57`, `missing-padding.base64url.sized.59`, `missing-padding.base64url.sized.62`, `missing-padding.base64url.issue.1`, `missing-padding.base64url.issue.2`, `missing-padding.base64url.issue.3`, `missing-padding.base64url.issue.9`, `missing-padding.base64url.issue.10`, `missing-padding.base64url.rfc.1`, `missing-padding.base64url.rfc.4`, `missing-padding.base64url.rfc.5`, `missing-padding.base64url.rfc.7`, `choice-missing-padding.base64.last.2`, `choice-missing-padding.base64.last.3`, `choice-missing-padding.base64.last.4`, `choice-missing-padding.base64.last.5`, `choice-missing-padding.base64.last.6`, `choice-missing-padding.base64.last.7`, `choice-missing-padding.base64.last.8`, `choice-missing-padding.base64.last.12`, `choice-missing-padding.base64.last.15`, `choice-missing-padding.base64.last.16`, `choice-missing-padding.base64.last.18`, `choice-missing-padding.base64.last.19`, `choice-missing-padding.base64.last.20`, `choice-missing-padding.base64.last.27`, `choice-missing-padding.base64.last.28`, `choice-missing-padding.base64.last.29`, `choice-missing-padding.base64.last.30`, `choice-missing-padding.base64.last.31`, `choice-missing-padding.base64.last.32`, `choice-missing-padding.base64.last.33`, `choice-missing-padding.base64.last.37`, `choice-missing-padding.base64.last.40`, `choice-missing-padding.base64.last.41`, `choice-missing-padding.base64.last.43`, `choice-missing-padding.base64.last.44`, `choice-missing-padding.base64.last.45`, `choice-missing-padding.base64.last.52`, `choice-missing-padding.base64.last.53`, `choice-missing-padding.base64.last.54`, `choice-missing-padding.base64.last.55`, `choice-missing-padding.base64.last.56`, `choice-missing-padding.base64.last.57`, `choice-missing-padding.base64.last.58`, `choice-missing-padding.base64.last.62`, `choice-missing-padding.base64.last.65`, `choice-missing-padding.base64.last.66`, `choice-missing-padding.base64.last.68`, `choice-missing-padding.base64.last.69`, `choice-missing-padding.base64.last.70`, `choice-missing-padding.base64.last.77`, `choice-missing-padding.base64.last.78`, `choice-missing-padding.base64.last.79`, `choice-missing-padding.base64.last.80`, `choice-missing-padding.base64.last.81`, `choice-missing-padding.base64.last.82`, `choice-missing-padding.base64.last.83`, `choice-missing-padding.base64.last.87`, `choice-missing-padding.base64.last.90`, `choice-missing-padding.base64.last.91`, `choice-missing-padding.base64.last.93`, `choice-missing-padding.base64.last.94`, `choice-missing-padding.base64.last.95`, `choice-missing-padding.base64.last.102`, `choice-missing-padding.base64.last.103`, `choice-missing-padding.base64.last.104`, `choice-missing-padding.base64.last.105`, `choice-missing-padding.base64.last.106`, `choice-missing-padding.base64.last.107`, `choice-missing-padding.base64.last.108`, `choice-missing-padding.base64.last.112`, `choice-missing-padding.base64.last.115`, `choice-missing-padding.base64.last.116`, `choice-missing-padding.base64.last.118`, `choice-missing-padding.base64.last.119`, `choice-missing-padding.base64.last.120`, `choice-missing-padding.base64.runs.1`, `choice-missing-padding.base64.runs.2`, `choice-missing-padding.base64.runs.3`, `choice-missing-padding.base64.runs.4`, `choice-missing-padding.base64.runs.5`, `choice-missing-padding.base64.runs.6`, `choice-missing-padding.base64.runs.7`, `choice-missing-padding.base64.runs.8`, `choice-missing-padding.base64.runs.9`, `choice-missing-padding.base64.runs.10`, `choice-missing-padding.base64.runs.11`, `choice-missing-padding.base64.runs.12`, `choice-missing-padding.base64.runs.13`, `choice-missing-padding.base64.runs.14`, `choice-missing-padding.base64.runs.15`, `choice-missing-padding.base64.within.5`, `choice-missing-padding.base64.within.6`, `choice-missing-padding.base64.within.7`, `choice-missing-padding.base64.within.8`, `choice-missing-padding.base64.within.9`, `choice-missing-padding.base64.within.10`, `choice-missing-padding.base64.within.11`, `choice-missing-padding.base64.within.12`, `choice-missing-padding.base64.within.15`, `choice-missing-padding.base64.within.16`, `choice-missing-padding.base64.within.19`, `choice-missing-padding.base64.within.20`, `choice-missing-padding.base64.within.21`, `choice-missing-padding.base64.within.22`, `choice-missing-padding.base64.within.23`, `choice-missing-padding.base64.within.25`, `choice-missing-padding.base64.within.26`, `choice-missing-padding.base64.within.27`, `choice-missing-padding.base64.within.28`, `choice-missing-padding.base64.within.29`, `choice-missing-padding.base64.within.30`, `choice-missing-padding.base64.within.32`, `choice-missing-padding.base64.within.33`, `choice-missing-padding.base64.within.37`, `choice-missing-padding.base64.within.38`, `choice-missing-padding.base64.within.39`, `choice-missing-padding.base64.within.40`, `choice-missing-padding.base64.within.41`, `choice-missing-padding.base64.within.42`, `choice-missing-padding.base64.within.43`, `choice-missing-padding.base64.within.44`, `choice-missing-padding.base64.within.45`, `choice-missing-padding.base64.within.46`, `choice-missing-padding.base64.within.47`, `choice-missing-padding.base64.within.48`, `choice-missing-padding.base64.character.22`, `choice-missing-padding.base64.character.37`, `choice-missing-padding.base64.character.38`, `choice-missing-padding.base64.character.39`, `choice-missing-padding.base64.character.40`, `choice-missing-padding.base64.character.41`, `choice-missing-padding.base64.other.19`, `choice-missing-padding.base64.other.23`, `choice-missing-padding.base64.other.27`, `choice-missing-padding.base64.other.31`, `choice-missing-padding.base64.other.35`, `choice-missing-padding.base64.long.4`, `choice-missing-padding.base64.long.5`, `choice-missing-padding.base64.long.11`, `choice-missing-padding.base64.long.12`, `choice-missing-padding.base64.long.14`, `choice-missing-padding.base64.long.18`, `choice-missing-padding.base64.long.19`, `choice-missing-padding.base64.long.21`, `choice-missing-padding.base64.long.25`, `choice-missing-padding.base64.long.26`, `choice-missing-padding.base64.long.32`, `choice-missing-padding.base64.long.33`, `choice-missing-padding.base64.long.35`, `choice-missing-padding.base64.long.39`, `choice-missing-padding.base64.long.40`, `choice-missing-padding.base64.long.42`, `choice-missing-padding.base64.long.46`, `choice-missing-padding.base64.long.47`, `choice-missing-padding.base64.long.53`, `choice-missing-padding.base64.long.54`, `choice-missing-padding.base64.long.56`, `choice-missing-padding.base64.long.60`, `choice-missing-padding.base64.long.61`, `choice-missing-padding.base64.long.63`, `choice-missing-padding.base64.long.67`, `choice-missing-padding.base64.long.68`, `choice-missing-padding.base64.long.74`, `choice-missing-padding.base64.long.75`, `choice-missing-padding.base64.long.77`, `choice-missing-padding.base64.long.81`, `choice-missing-padding.base64.long.82`, `choice-missing-padding.base64.long.84`, `choice-missing-padding.base64.sized.25`, `choice-missing-padding.base64.sized.28`, `choice-missing-padding.base64.sized.29`, `choice-missing-padding.base64.sized.32`, `choice-missing-padding.base64.sized.34`, `choice-missing-padding.base64.sized.37`, `choice-missing-padding.base64.sized.39`, `choice-missing-padding.base64.sized.42`, `choice-missing-padding.base64.sized.49`, `choice-missing-padding.base64.sized.52`, `choice-missing-padding.base64.issue.4`, `choice-missing-padding.base64.issue.5`, `choice-missing-padding.base64.issue.6`, `choice-missing-padding.base64.issue.7`, `choice-missing-padding.base64.issue.8`, `choice-missing-padding.base64.octets.5`, `choice-missing-padding.base64.octets.8`, `choice-missing-padding.base64.octets.10`, `choice-missing-padding.base64.octets.11`, `choice-missing-padding.base64.octets.13`, `choice-missing-padding.base64.octets.14`, `choice-missing-padding.base64.off.1`, `choice-missing-padding.base64.off.2`, `choice-missing-padding.base64.off.3`, `choice-missing-padding.base64.off.9`, `choice-missing-padding.base64.off.10`, `choice-missing-padding.base64url.last.2`, `choice-missing-padding.base64url.last.3`, `choice-missing-padding.base64url.last.4`, `choice-missing-padding.base64url.last.5`, `choice-missing-padding.base64url.last.6`, `choice-missing-padding.base64url.last.7`, `choice-missing-padding.base64url.last.8`, `choice-missing-padding.base64url.last.12`, `choice-missing-padding.base64url.last.15`, `choice-missing-padding.base64url.last.16`, `choice-missing-padding.base64url.last.18`, `choice-missing-padding.base64url.last.19`, `choice-missing-padding.base64url.last.20`, `choice-missing-padding.base64url.last.27`, `choice-missing-padding.base64url.last.28`, `choice-missing-padding.base64url.last.29`, `choice-missing-padding.base64url.last.30`, `choice-missing-padding.base64url.last.31`, `choice-missing-padding.base64url.last.32`, `choice-missing-padding.base64url.last.33`, `choice-missing-padding.base64url.last.37`, `choice-missing-padding.base64url.last.40`, `choice-missing-padding.base64url.last.41`, `choice-missing-padding.base64url.last.43`, `choice-missing-padding.base64url.last.44`, `choice-missing-padding.base64url.last.45`, `choice-missing-padding.base64url.last.52`, `choice-missing-padding.base64url.last.53`, `choice-missing-padding.base64url.last.54`, `choice-missing-padding.base64url.last.55`, `choice-missing-padding.base64url.last.56`, `choice-missing-padding.base64url.last.57`, `choice-missing-padding.base64url.last.58`, `choice-missing-padding.base64url.last.62`, `choice-missing-padding.base64url.last.65`, `choice-missing-padding.base64url.last.66`, `choice-missing-padding.base64url.last.68`, `choice-missing-padding.base64url.last.69`, `choice-missing-padding.base64url.last.70`, `choice-missing-padding.base64url.last.77`, `choice-missing-padding.base64url.last.78`, `choice-missing-padding.base64url.last.79`, `choice-missing-padding.base64url.last.80`, `choice-missing-padding.base64url.last.81`, `choice-missing-padding.base64url.last.82`, `choice-missing-padding.base64url.last.83`, `choice-missing-padding.base64url.last.87`, `choice-missing-padding.base64url.last.90`, `choice-missing-padding.base64url.last.91`, `choice-missing-padding.base64url.last.93`, `choice-missing-padding.base64url.last.94`, `choice-missing-padding.base64url.last.95`, `choice-missing-padding.base64url.last.102`, `choice-missing-padding.base64url.last.103`, `choice-missing-padding.base64url.last.104`, `choice-missing-padding.base64url.last.105`, `choice-missing-padding.base64url.last.106`, `choice-missing-padding.base64url.last.107`, `choice-missing-padding.base64url.last.108`, `choice-missing-padding.base64url.last.112`, `choice-missing-padding.base64url.last.115`, `choice-missing-padding.base64url.last.116`, `choice-missing-padding.base64url.last.118`, `choice-missing-padding.base64url.last.119`, `choice-missing-padding.base64url.last.120`, `choice-missing-padding.base64url.runs.1`, `choice-missing-padding.base64url.runs.2`, `choice-missing-padding.base64url.runs.3`, `choice-missing-padding.base64url.runs.4`, `choice-missing-padding.base64url.runs.5`, `choice-missing-padding.base64url.runs.6`, `choice-missing-padding.base64url.runs.7`, `choice-missing-padding.base64url.runs.8`, `choice-missing-padding.base64url.runs.9`, `choice-missing-padding.base64url.runs.10`, `choice-missing-padding.base64url.runs.11`, `choice-missing-padding.base64url.runs.12`, `choice-missing-padding.base64url.runs.13`, `choice-missing-padding.base64url.runs.14`, `choice-missing-padding.base64url.runs.15`, `choice-missing-padding.base64url.within.5`, `choice-missing-padding.base64url.within.6`, `choice-missing-padding.base64url.within.7`, `choice-missing-padding.base64url.within.8`, `choice-missing-padding.base64url.within.9`, `choice-missing-padding.base64url.within.10`, `choice-missing-padding.base64url.within.11`, `choice-missing-padding.base64url.within.12`, `choice-missing-padding.base64url.within.15`, `choice-missing-padding.base64url.within.16`, `choice-missing-padding.base64url.within.19`, `choice-missing-padding.base64url.within.20`, `choice-missing-padding.base64url.within.21`, `choice-missing-padding.base64url.within.22`, `choice-missing-padding.base64url.within.23`, `choice-missing-padding.base64url.within.25`, `choice-missing-padding.base64url.within.26`, `choice-missing-padding.base64url.within.27`, `choice-missing-padding.base64url.within.28`, `choice-missing-padding.base64url.within.29`, `choice-missing-padding.base64url.within.30`, `choice-missing-padding.base64url.within.32`, `choice-missing-padding.base64url.within.33`, `choice-missing-padding.base64url.within.37`, `choice-missing-padding.base64url.within.38`, `choice-missing-padding.base64url.within.39`, `choice-missing-padding.base64url.within.40`, `choice-missing-padding.base64url.within.41`, `choice-missing-padding.base64url.within.42`, `choice-missing-padding.base64url.within.43`, `choice-missing-padding.base64url.within.44`, `choice-missing-padding.base64url.within.45`, `choice-missing-padding.base64url.within.46`, `choice-missing-padding.base64url.within.47`, `choice-missing-padding.base64url.within.48`, `choice-missing-padding.base64url.character.22`, `choice-missing-padding.base64url.character.37`, `choice-missing-padding.base64url.character.38`, `choice-missing-padding.base64url.character.39`, `choice-missing-padding.base64url.character.40`, `choice-missing-padding.base64url.character.41`, `choice-missing-padding.base64url.other.19`, `choice-missing-padding.base64url.other.23`, `choice-missing-padding.base64url.other.27`, `choice-missing-padding.base64url.other.31`, `choice-missing-padding.base64url.other.35`, `choice-missing-padding.base64url.long.4`, `choice-missing-padding.base64url.long.5`, `choice-missing-padding.base64url.long.11`, `choice-missing-padding.base64url.long.12`, `choice-missing-padding.base64url.long.14`, `choice-missing-padding.base64url.long.18`, `choice-missing-padding.base64url.long.19`, `choice-missing-padding.base64url.long.21`, `choice-missing-padding.base64url.long.25`, `choice-missing-padding.base64url.long.26`, `choice-missing-padding.base64url.long.32`, `choice-missing-padding.base64url.long.33`, `choice-missing-padding.base64url.long.35`, `choice-missing-padding.base64url.long.39`, `choice-missing-padding.base64url.long.40`, `choice-missing-padding.base64url.long.42`, `choice-missing-padding.base64url.long.46`, `choice-missing-padding.base64url.long.47`, `choice-missing-padding.base64url.long.53`, `choice-missing-padding.base64url.long.54`, `choice-missing-padding.base64url.long.56`, `choice-missing-padding.base64url.long.60`, `choice-missing-padding.base64url.long.61`, `choice-missing-padding.base64url.long.63`, `choice-missing-padding.base64url.long.67`, `choice-missing-padding.base64url.long.68`, `choice-missing-padding.base64url.long.74`, `choice-missing-padding.base64url.long.75`, `choice-missing-padding.base64url.long.77`, `choice-missing-padding.base64url.long.81`, `choice-missing-padding.base64url.long.82`, `choice-missing-padding.base64url.long.84`, `choice-missing-padding.base64url.sized.25`, `choice-missing-padding.base64url.sized.28`, `choice-missing-padding.base64url.sized.29`, `choice-missing-padding.base64url.sized.32`, `choice-missing-padding.base64url.sized.34`, `choice-missing-padding.base64url.sized.37`, `choice-missing-padding.base64url.sized.39`, `choice-missing-padding.base64url.sized.42`, `choice-missing-padding.base64url.sized.49`, `choice-missing-padding.base64url.sized.52`, `choice-missing-padding.base64url.issue.4`, `choice-missing-padding.base64url.issue.5`, `choice-missing-padding.base64url.issue.6`, `choice-missing-padding.base64url.issue.7`, `choice-missing-padding.base64url.issue.8`, `choice-missing-padding.base64url.octets.5`, `choice-missing-padding.base64url.octets.8`, `choice-missing-padding.base64url.octets.10`, `choice-missing-padding.base64url.octets.11`, `choice-missing-padding.base64url.octets.13`, `choice-missing-padding.base64url.octets.14`, `choice-missing-padding.base64url.off.1`, `choice-missing-padding.base64url.off.2`, `choice-missing-padding.base64url.off.3`, `choice-missing-padding.base64url.off.9`, `choice-missing-padding.base64url.off.10` |
| Under `allow_missing_padding` the length is judged before the characters only where the text is of 4n + 1 characters and does not end in `=`. #55's point 4 and its table conflict: its words, read as judging first the length of the characters before the padding, refuse `TWFuT=` for `LENGTH` where the table refuses it for `PADDING` at 5; read as judging the whole length first, as RFC 7515 appendix C does, they refuse `TQ===` and `TWE==` for `LENGTH` where the table refuses each for `TRAILING` at 4. The suite follows the table: the table contradicts the words at `TWFuT=`, and appendix C's reading of the words contradicts the table at `TQ===` and `TWE==`. The row names every case whose answer differs under any of three other readings: those two, and the length judged after the scan from the left | ltr8-io/ltr8-bytes#55, point 4, proposed; the conflict awaits a ruling | `choice-missing-padding.base64.last.2`, `choice-missing-padding.base64.last.6`, `choice-missing-padding.base64.last.7`, `choice-missing-padding.base64.last.8`, `choice-missing-padding.base64.last.12`, `choice-missing-padding.base64.last.15`, `choice-missing-padding.base64.last.18`, `choice-missing-padding.base64.last.27`, `choice-missing-padding.base64.last.31`, `choice-missing-padding.base64.last.32`, `choice-missing-padding.base64.last.33`, `choice-missing-padding.base64.last.37`, `choice-missing-padding.base64.last.40`, `choice-missing-padding.base64.last.43`, `choice-missing-padding.base64.last.52`, `choice-missing-padding.base64.last.56`, `choice-missing-padding.base64.last.57`, `choice-missing-padding.base64.last.58`, `choice-missing-padding.base64.last.62`, `choice-missing-padding.base64.last.65`, `choice-missing-padding.base64.last.68`, `choice-missing-padding.base64.last.77`, `choice-missing-padding.base64.last.81`, `choice-missing-padding.base64.last.82`, `choice-missing-padding.base64.last.83`, `choice-missing-padding.base64.last.87`, `choice-missing-padding.base64.last.90`, `choice-missing-padding.base64.last.93`, `choice-missing-padding.base64.last.102`, `choice-missing-padding.base64.last.106`, `choice-missing-padding.base64.last.107`, `choice-missing-padding.base64.last.108`, `choice-missing-padding.base64.last.112`, `choice-missing-padding.base64.last.115`, `choice-missing-padding.base64.last.118`, `choice-missing-padding.base64.runs.2`, `choice-missing-padding.base64.runs.4`, `choice-missing-padding.base64.runs.5`, `choice-missing-padding.base64.runs.6`, `choice-missing-padding.base64.runs.12`, `choice-missing-padding.base64.runs.14`, `choice-missing-padding.base64.within.6`, `choice-missing-padding.base64.within.9`, `choice-missing-padding.base64.within.10`, `choice-missing-padding.base64.within.12`, `choice-missing-padding.base64.within.15`, `choice-missing-padding.base64.within.20`, `choice-missing-padding.base64.within.21`, `choice-missing-padding.base64.within.25`, `choice-missing-padding.base64.within.30`, `choice-missing-padding.base64.within.33`, `choice-missing-padding.base64.within.37`, `choice-missing-padding.base64.within.42`, `choice-missing-padding.base64.within.47`, `choice-missing-padding.base64.character.14`, `choice-missing-padding.base64.character.15`, `choice-missing-padding.base64.character.16`, `choice-missing-padding.base64.character.17`, `choice-missing-padding.base64.character.18`, `choice-missing-padding.base64.character.19`, `choice-missing-padding.base64.character.20`, `choice-missing-padding.base64.character.21`, `choice-missing-padding.base64.character.22`, `choice-missing-padding.base64.character.37`, `choice-missing-padding.base64.character.38`, `choice-missing-padding.base64.character.39`, `choice-missing-padding.base64.character.40`, `choice-missing-padding.base64.character.41`, `choice-missing-padding.base64.other.18`, `choice-missing-padding.base64.other.19`, `choice-missing-padding.base64.other.22`, `choice-missing-padding.base64.other.23`, `choice-missing-padding.base64.other.26`, `choice-missing-padding.base64.other.27`, `choice-missing-padding.base64.other.30`, `choice-missing-padding.base64.other.31`, `choice-missing-padding.base64.other.34`, `choice-missing-padding.base64.other.35`, `choice-missing-padding.base64.long.14`, `choice-missing-padding.base64.long.21`, `choice-missing-padding.base64.long.35`, `choice-missing-padding.base64.long.42`, `choice-missing-padding.base64.long.56`, `choice-missing-padding.base64.long.63`, `choice-missing-padding.base64.long.77`, `choice-missing-padding.base64.long.84`, `choice-missing-padding.base64.sized.34`, `choice-missing-padding.base64.sized.37`, `choice-missing-padding.base64.sized.39`, `choice-missing-padding.base64.sized.42`, `choice-missing-padding.base64.sized.49`, `choice-missing-padding.base64.sized.52`, `choice-missing-padding.base64.issue.6`, `choice-missing-padding.base64.issue.7`, `choice-missing-padding.base64.issue.8`, `choice-missing-padding.base64.octets.5`, `choice-missing-padding.base64.octets.10`, `choice-missing-padding.base64.octets.11`, `choice-missing-padding.base64.octets.13`, `choice-missing-padding.base64.octets.14`, `choice-missing-padding.base64url.last.2`, `choice-missing-padding.base64url.last.6`, `choice-missing-padding.base64url.last.7`, `choice-missing-padding.base64url.last.8`, `choice-missing-padding.base64url.last.12`, `choice-missing-padding.base64url.last.15`, `choice-missing-padding.base64url.last.18`, `choice-missing-padding.base64url.last.27`, `choice-missing-padding.base64url.last.31`, `choice-missing-padding.base64url.last.32`, `choice-missing-padding.base64url.last.33`, `choice-missing-padding.base64url.last.37`, `choice-missing-padding.base64url.last.40`, `choice-missing-padding.base64url.last.43`, `choice-missing-padding.base64url.last.52`, `choice-missing-padding.base64url.last.56`, `choice-missing-padding.base64url.last.57`, `choice-missing-padding.base64url.last.58`, `choice-missing-padding.base64url.last.62`, `choice-missing-padding.base64url.last.65`, `choice-missing-padding.base64url.last.68`, `choice-missing-padding.base64url.last.77`, `choice-missing-padding.base64url.last.81`, `choice-missing-padding.base64url.last.82`, `choice-missing-padding.base64url.last.83`, `choice-missing-padding.base64url.last.87`, `choice-missing-padding.base64url.last.90`, `choice-missing-padding.base64url.last.93`, `choice-missing-padding.base64url.last.102`, `choice-missing-padding.base64url.last.106`, `choice-missing-padding.base64url.last.107`, `choice-missing-padding.base64url.last.108`, `choice-missing-padding.base64url.last.112`, `choice-missing-padding.base64url.last.115`, `choice-missing-padding.base64url.last.118`, `choice-missing-padding.base64url.runs.2`, `choice-missing-padding.base64url.runs.4`, `choice-missing-padding.base64url.runs.5`, `choice-missing-padding.base64url.runs.6`, `choice-missing-padding.base64url.runs.12`, `choice-missing-padding.base64url.runs.14`, `choice-missing-padding.base64url.within.6`, `choice-missing-padding.base64url.within.9`, `choice-missing-padding.base64url.within.10`, `choice-missing-padding.base64url.within.12`, `choice-missing-padding.base64url.within.15`, `choice-missing-padding.base64url.within.20`, `choice-missing-padding.base64url.within.21`, `choice-missing-padding.base64url.within.25`, `choice-missing-padding.base64url.within.30`, `choice-missing-padding.base64url.within.33`, `choice-missing-padding.base64url.within.37`, `choice-missing-padding.base64url.within.42`, `choice-missing-padding.base64url.within.47`, `choice-missing-padding.base64url.character.14`, `choice-missing-padding.base64url.character.15`, `choice-missing-padding.base64url.character.16`, `choice-missing-padding.base64url.character.17`, `choice-missing-padding.base64url.character.18`, `choice-missing-padding.base64url.character.19`, `choice-missing-padding.base64url.character.20`, `choice-missing-padding.base64url.character.21`, `choice-missing-padding.base64url.character.22`, `choice-missing-padding.base64url.character.37`, `choice-missing-padding.base64url.character.38`, `choice-missing-padding.base64url.character.39`, `choice-missing-padding.base64url.character.40`, `choice-missing-padding.base64url.character.41`, `choice-missing-padding.base64url.other.18`, `choice-missing-padding.base64url.other.19`, `choice-missing-padding.base64url.other.22`, `choice-missing-padding.base64url.other.23`, `choice-missing-padding.base64url.other.26`, `choice-missing-padding.base64url.other.27`, `choice-missing-padding.base64url.other.30`, `choice-missing-padding.base64url.other.31`, `choice-missing-padding.base64url.other.34`, `choice-missing-padding.base64url.other.35`, `choice-missing-padding.base64url.long.14`, `choice-missing-padding.base64url.long.21`, `choice-missing-padding.base64url.long.35`, `choice-missing-padding.base64url.long.42`, `choice-missing-padding.base64url.long.56`, `choice-missing-padding.base64url.long.63`, `choice-missing-padding.base64url.long.77`, `choice-missing-padding.base64url.long.84`, `choice-missing-padding.base64url.sized.34`, `choice-missing-padding.base64url.sized.37`, `choice-missing-padding.base64url.sized.39`, `choice-missing-padding.base64url.sized.42`, `choice-missing-padding.base64url.sized.49`, `choice-missing-padding.base64url.sized.52`, `choice-missing-padding.base64url.issue.6`, `choice-missing-padding.base64url.issue.7`, `choice-missing-padding.base64url.issue.8`, `choice-missing-padding.base64url.octets.5`, `choice-missing-padding.base64url.octets.10`, `choice-missing-padding.base64url.octets.11`, `choice-missing-padding.base64url.octets.13`, `choice-missing-padding.base64url.octets.14` |
| Under `allow_missing_padding`, `length`, `min_length` and `max_length` count the octets from the text's size as with it off. The row marks every case answered by an item the point lists: each set case of base64 or base64url that sets one of the three | ltr8-io/ltr8-bytes#55, point 5, proposed | `choice-missing-padding.base64.sized.1`, `choice-missing-padding.base64.sized.2`, `choice-missing-padding.base64.sized.3`, `choice-missing-padding.base64.sized.4`, `choice-missing-padding.base64.sized.5`, `choice-missing-padding.base64.sized.6`, `choice-missing-padding.base64.sized.7`, `choice-missing-padding.base64.sized.8`, `choice-missing-padding.base64.sized.9`, `choice-missing-padding.base64.sized.10`, `choice-missing-padding.base64.sized.11`, `choice-missing-padding.base64.sized.12`, `choice-missing-padding.base64.sized.13`, `choice-missing-padding.base64.sized.14`, `choice-missing-padding.base64.sized.15`, `choice-missing-padding.base64.sized.16`, `choice-missing-padding.base64.sized.17`, `choice-missing-padding.base64.sized.18`, `choice-missing-padding.base64.sized.19`, `choice-missing-padding.base64.sized.20`, `choice-missing-padding.base64.sized.21`, `choice-missing-padding.base64.sized.22`, `choice-missing-padding.base64.sized.23`, `choice-missing-padding.base64.sized.24`, `choice-missing-padding.base64.sized.25`, `choice-missing-padding.base64.sized.26`, `choice-missing-padding.base64.sized.27`, `choice-missing-padding.base64.sized.28`, `choice-missing-padding.base64.sized.29`, `choice-missing-padding.base64.sized.30`, `choice-missing-padding.base64.sized.31`, `choice-missing-padding.base64.sized.32`, `choice-missing-padding.base64.sized.33`, `choice-missing-padding.base64.sized.34`, `choice-missing-padding.base64.sized.35`, `choice-missing-padding.base64.sized.36`, `choice-missing-padding.base64.sized.37`, `choice-missing-padding.base64.sized.38`, `choice-missing-padding.base64.sized.39`, `choice-missing-padding.base64.sized.40`, `choice-missing-padding.base64.sized.41`, `choice-missing-padding.base64.sized.42`, `choice-missing-padding.base64.sized.43`, `choice-missing-padding.base64.sized.44`, `choice-missing-padding.base64.sized.45`, `choice-missing-padding.base64.sized.46`, `choice-missing-padding.base64.sized.47`, `choice-missing-padding.base64.sized.48`, `choice-missing-padding.base64.sized.49`, `choice-missing-padding.base64.sized.50`, `choice-missing-padding.base64.sized.51`, `choice-missing-padding.base64.sized.52`, `choice-missing-padding.base64.sized.53`, `choice-missing-padding.base64.sized.54`, `choice-missing-padding.base64.sized.55`, `choice-missing-padding.base64.sized.56`, `choice-missing-padding.base64.sized.57`, `choice-missing-padding.base64.sized.58`, `choice-missing-padding.base64.sized.59`, `choice-missing-padding.base64.sized.60`, `choice-missing-padding.base64.sized.61`, `choice-missing-padding.base64.sized.62`, `choice-missing-padding.base64.sized.63`, `choice-missing-padding.base64url.sized.1`, `choice-missing-padding.base64url.sized.2`, `choice-missing-padding.base64url.sized.3`, `choice-missing-padding.base64url.sized.4`, `choice-missing-padding.base64url.sized.5`, `choice-missing-padding.base64url.sized.6`, `choice-missing-padding.base64url.sized.7`, `choice-missing-padding.base64url.sized.8`, `choice-missing-padding.base64url.sized.9`, `choice-missing-padding.base64url.sized.10`, `choice-missing-padding.base64url.sized.11`, `choice-missing-padding.base64url.sized.12`, `choice-missing-padding.base64url.sized.13`, `choice-missing-padding.base64url.sized.14`, `choice-missing-padding.base64url.sized.15`, `choice-missing-padding.base64url.sized.16`, `choice-missing-padding.base64url.sized.17`, `choice-missing-padding.base64url.sized.18`, `choice-missing-padding.base64url.sized.19`, `choice-missing-padding.base64url.sized.20`, `choice-missing-padding.base64url.sized.21`, `choice-missing-padding.base64url.sized.22`, `choice-missing-padding.base64url.sized.23`, `choice-missing-padding.base64url.sized.24`, `choice-missing-padding.base64url.sized.25`, `choice-missing-padding.base64url.sized.26`, `choice-missing-padding.base64url.sized.27`, `choice-missing-padding.base64url.sized.28`, `choice-missing-padding.base64url.sized.29`, `choice-missing-padding.base64url.sized.30`, `choice-missing-padding.base64url.sized.31`, `choice-missing-padding.base64url.sized.32`, `choice-missing-padding.base64url.sized.33`, `choice-missing-padding.base64url.sized.34`, `choice-missing-padding.base64url.sized.35`, `choice-missing-padding.base64url.sized.36`, `choice-missing-padding.base64url.sized.37`, `choice-missing-padding.base64url.sized.38`, `choice-missing-padding.base64url.sized.39`, `choice-missing-padding.base64url.sized.40`, `choice-missing-padding.base64url.sized.41`, `choice-missing-padding.base64url.sized.42`, `choice-missing-padding.base64url.sized.43`, `choice-missing-padding.base64url.sized.44`, `choice-missing-padding.base64url.sized.45`, `choice-missing-padding.base64url.sized.46`, `choice-missing-padding.base64url.sized.47`, `choice-missing-padding.base64url.sized.48`, `choice-missing-padding.base64url.sized.49`, `choice-missing-padding.base64url.sized.50`, `choice-missing-padding.base64url.sized.51`, `choice-missing-padding.base64url.sized.52`, `choice-missing-padding.base64url.sized.53`, `choice-missing-padding.base64url.sized.54`, `choice-missing-padding.base64url.sized.55`, `choice-missing-padding.base64url.sized.56`, `choice-missing-padding.base64url.sized.57`, `choice-missing-padding.base64url.sized.58`, `choice-missing-padding.base64url.sized.59`, `choice-missing-padding.base64url.sized.60`, `choice-missing-padding.base64url.sized.61`, `choice-missing-padding.base64url.sized.62`, `choice-missing-padding.base64url.sized.63` |
| A parser of base32 or base16 is not made with `allow_missing_padding` set, as options that admit nothing make none, and is made as without it where it is `false`, which a host whose options are one type cannot tell from unset | this README, Missing padding; #55 proposes no base32 option and says nothing of a parser given it | `choice-missing-padding.base32.set.1`, `choice-missing-padding.base32.set.2`, `choice-missing-padding.base32.off.1`, `choice-missing-padding.base32.off.2`, `choice-missing-padding.base32.off.3`, `choice-missing-padding.base32.off.4`, `choice-missing-padding.base16.set.1`, `choice-missing-padding.base16.set.2`, `choice-missing-padding.base16.off.1`, `choice-missing-padding.base16.off.2`, `choice-missing-padding.base16.off.3`, `choice-missing-padding.base32.write-off.1`, `choice-missing-padding.base32.write-off.2`, `choice-missing-padding.base32.write-off.3`, `choice-missing-padding.base16.write-off.1`, `choice-missing-padding.base16.write-off.2`, `choice-missing-padding.base16.write-off.3` |

## The families

| Family | Cases | What it aims at | Answers from |
|---|---:|---|---|
| [`alphabets`](alphabets.json) | 554 | Each ASCII character in a quantum of each format, of the alphabet or not | RFC 4648 sections 3.3, 4, 5, 6, 8 |
| [`beyond-ascii`](beyond-ascii.json) | 320 | Characters beyond ASCII in each place of a quantum, added to one, about 24 characters in base64, before the index of a base32 text's padding, and one of each leading octet of UTF-8 | section 3.3; the length in code points |
| [`choice-length-limit`](choice-length-limit.json) | 495 | Numbers of octets at a limit and either side, counted in code points, in texts beyond ASCII, with characters of each leading octet of UTF-8, malformed and padded, and in base64 and base64url texts of 24 characters or more, which a port may hand to its host's decoder; the default and the upper bound, by the options that make a parser and those that make none, and by writes under them; a text whose code points, octets of UTF-8, UTF-16 units and octets counted all differ, refused with its count | this README, The options |
| [`choice-missing-padding`](choice-missing-padding.json) | 985 | The texts and the writes of `missing-padding`, each under the id it has there, read and written with `allow_missing_padding` set; #55's table with it `false`; base32 and base16 with it set, which make no parser, and `false`; and writes of each format with it `false` | ltr8-io/ltr8-bytes#55, proposed and not ruled; this README, Missing padding |
| [`choice-trailing-bits`](choice-trailing-bits.json) | 62 | Final characters with bits beyond the last octet set, accepted | the library's choice, under section 3.5 |
| [`first-fault`](first-fault.json) | 35 | Texts with two faults, refused for the one judged first | this README's order |
| [`host-decoders`](host-decoders.json) | 149 | Texts that a language's own decoder takes: line feeds, carriage returns, spaces and tabs, alone and in runs that leave the length whole, lines as MIME writes them, and padding short of a quantum or past one | sections 3.2, 3.3, 4, 5, 6, 8 |
| [`lengths`](lengths.json) | 70 | Every length to three quanta and one more | sections 4, 5, 6, 8 |
| [`long-texts`](long-texts.json) | 324 | Base64 and base64url texts of whole quanta just under, at and past 24 characters and 64 octets, from which a port may hand a text to its host's decoder: accepted, and refused for each reason in the first quantum, inside and in the last, as text and as octets that are no UTF-8 | sections 4, 5; this README, The reasons |
| [`missing-padding`](missing-padding.json) | 942 | Base64 and base64url texts whose last quantum is each length with each number of `=`, after whole quanta either side of 24 and 64 characters; more `=`; a quantum and more after it; characters outside the alphabet in each place; the options of length; #55's table; texts of RFC 7515 and RFC 9651; octets that are no UTF-8; each read with no option; and octets of each remainder of three written, padded | sections 3.2, 3.3, 4, 5 |
| [`module-tables`](module-tables.json) | 48 | Refusals and reads first stated as one port's test tables, of which no port is the reference | as each case's format |
| [`no-utf8`](no-utf8.json) | 659 | Octets that are no UTF-8: an octet that continues nothing, alone and in each place, a character cut short, overlong forms, encoded surrogates and octets that UTF-8 never has, a whole character among them, faults at once, and sizes that an option refuses, among them sizes whose characters and octets give a different number of octets, each refused with its count | section 3.3; this README, The formats and The options |
| [`octets`](octets.json) | 724 | Every octet value, every length to 20, long runs, base16 in each case | sections 4, 5, 6, 8; the text Python writes |
| [`options`](options.json) | 226 | `length`, `min_length`, `max_length` at their bounds, together, before the form of the text, and refused | this README |
| [`padding`](padding.json) | 145 | `=` in every place of a final quantum and the one before it, alone and in runs, one of more than 4,096 among them | sections 3.2, 4, 6 |
| [`rfc-vectors`](rfc-vectors.json) | 28 | RFC 4648 section 10's test vectors | section 10 |
| [`sampled`](sampled.json) | 600 | Texts drawn at random from each alphabet, `=` and a few others, to 64 characters | as each case's format |
| [`writing`](writing.json) | 424 | Octets written: RFC 4648 section 10's and every octet value, under no option; and under `length`, `min_length` and `max_length` at each bound and either side, together and in their order, and of 23 to 25 octets, about which a port may hand octets to its host's encoder, refused with the octets as the count | sections 4, 5, 6, 8, 10; this README, The options and A write |
| Total | 6,790 | | |

Every verdict and every value in the suite is computed twice: by `../tools/write_cases.py`'s own
scan, written from this README, and by Python's codecs (`binascii.a2b_base64` in strict mode,
`base64.b32decode`, `base64.b16decode`), which share nothing with it, and the text written by
Python's encoders. The strict mode of Python 3.11 takes padding past a whole quantum, so the writer
refuses that before it asks. A case is written only where the two agree. The reason and the index
are the scan's, by the rules above; the RFC names neither.

A `value` case's text is Python's encoders', read back to the same octets by the scan, under the
case's options, and by the codecs, and its octets are judged by the options as the read of that
text is. Each value read and refused for an option of length is written again so, and refused for
the same option with the case's count, or the writer stops. `../tools/check.py` judges every case a
second way, by means of its own: it spells each value's text by packing its bits, judges it by the
options as The options state them, and holds every `value` case to that, written or refused, the
text and the count; and it counts every read case's octets by its size, the characters of octets
that are no UTF-8 by the Unicode Standard's Table 3-7, and holds the option each breaks first and
each count to that.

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
no parser, and `false`; in `missing-padding` the same text under each id, read with no option; and
the writes with the option set of octets of each remainder of three and refused for `max_length` and
`length`, each answered as the write of the same id in `missing-padding`, and a write with it
`false` in each format.

## The tools

They are in [`../tools/`](../tools/) and need Python 3.11 or later and nothing else.

```bash
python3 conformance/tools/write_cases.py        # writes the families
python3 conformance/tools/write_cases.py --check
python3 conformance/tools/check.py              # the contract, the counts, the writes, the writer
python3 conformance/tools/check.py --cases DIR  # another directory, without the writer
python3 conformance/tools/ltr8cases.py plant --kind answer --out DIR  # a copy with wrong answers
python3 conformance/tools/ltr8cases.py plant --kind layout --out DIR  # a copy with breaches
python3 conformance/tools/ltr8cases.py plant --kind write --out DIR   # a copy with wrong counts
ruff check conformance/tools           # the lint, by tools/ruff.toml; it needs ruff
ruff format --check conformance/tools  # the layout, by the same
```

`ltr8cases.py` is ltr8-io-standards' shared code, copied byte for byte; it is changed there and
synced. A new case goes at the end of its group in `write_cases.py`, so that no id moves; a new
family is a new file here, written by the tool, with its row in the table above.
