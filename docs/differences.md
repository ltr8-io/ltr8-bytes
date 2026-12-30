# Where the ports differ on purpose

A difference between two ports is a defect in one of them unless it is listed here. An entry says
what differs, why, and whether it changes an answer: one that does has a rule in the conformance
suite, named in the entry, so that the suite expects it and nothing else.

## Ones that change an answer

None. The suite at `v1.0.0` allowed one, the Java's `DECODER`: its 1.0.0 hands a base64 or
base64url text of 24 characters or more, held in a `String` or a `StringBuilder`, or of 64 octets
or more, whose length is right, to `java.util.Base64`, and refuses a text that decoder refuses for
`DECODER`, with no index. The suite holds every port to each case's reason and index
(ltr8-io/ltr8-bytes#54), so the Java at 1.0.0 fails the cases of such texts that are refused for a
character, for padding or for a character after it, whose answer the other four ports give. The
owner ruled on 2026-12-22 that the library provides a path to get the index, by a potentially
slower read over the data, which runs only when the caller asks, and then, of the Java as built,
"keep it as is. No extra method required." ([`surface.md`](surface.md), What is ruled, and what
awaits a ruling).

On the Java's `main`, not released, a read of a `BytesFormat` of a text that `java.util.Base64`
refuses reads the text a second time by the library's own scan, where the read calls its refusal,
and gives the reason and the index every other port gives. The `tryRead` forms and `isValid` do not
run that read, and answer neither. `DECODER` and `BytesRefusal` are removed there, with
`BytesParser` (ltr8-io/ltr8-bytes-java#24). That no difference stays here is this hub's reading of
what the rulings leave, and awaits the owner.

## Ones that change no answer

- **What a text is differs, and with it what an index counts.** The Java reads a text, whose index
  counts UTF-16 units, and octets, whose index counts octets. The TypeScript reads a string, and
  counts UTF-16 units. The Python reads a `str`, and counts code points, and on its `main`, not
  released, octets too, whose index counts octets. The Go reads a `string` or a range of a
  `[]byte`, and the Rust anything that gives its bytes, a `str` or octets, and each counts bytes.
  The number is the same in each where every character before the index is ASCII. It parts for
  base32's `PADDING` alone, which is judged before the characters that stand ahead of it: the text
  `éAAAAA==` is refused at 6 by the Java, the TypeScript and the Python, and at 7 by the Go and the
  Rust.
- **A refusal of length has no index, as each host says so.** It is -1 in the Java and the Go,
  absent in the TypeScript, and `None` in the Python and the Rust. On the TypeScript's `main`, not
  released, it is handed as `undefined` to a caller's refusal.
- **A part of a larger text is read as each language reads one.** In the Java, `from` and `to`, and
  in the Python, `pos` and `endpos`, give the part, and an index counts from the start of the whole
  text. The Rust takes a slice, whose start an index counts from. The Go takes a slice too, and on
  its `main`, not released, `from` and `to` of the reads whose name ends `Range` or `Bytes` give the
  part, and an index counts from the whole text's start. The TypeScript's 1.0.0 has no read of a
  part. On its `main`, not released, `from` and `to` of every read give the part, in UTF-16 units,
  and an index counts from the whole text's start.
- **The Go has zero values.** Every type there has one. On its `main`, not released, the zero
  `Encoding` is the option not set, and `NewFormat` makes base64's format of it, as the Java's, the
  TypeScript's, the Python's and the Rust's builders and constructors make base64's where no
  encoding is given. The zero `Format` is no format a caller made, and each of its methods panics:
  it is a fault of the program, and no refusal of a text. `NewFormat` refuses an `Encoding` that is
  none of the four with an `error`. The Java and the Rust have no such value, and the TypeScript and
  the Python refuse a string that names none of the four.
- **Some entry points are not in every port**, and no answer of the suite needs one.
  - Why a text is refused, without raising: the Python has no such read, and raises, and nor have
    the Java's and the TypeScript's `main`, not released, whose reads raise what the format's read
    refusal answers. The Go and the Rust answer an `error` and a `Result`.
  - The octets read into a caller's array: the Java has it, and on its `main`, not released, the
    Go, `ParseInto`. On the Rust's `main`, not released, `read_into` appends them to a caller's
    `Vec<u8>`.
  - The text written into a caller's array at an offset: the Java alone has it. On their `main`, not
    released, the Go's `Append` and the Rust's `write` append it to the caller's slice or sink.
  - The count of characters from a number of octets: the Java alone has it. The count of octets
    from a text's size, unread: the Java has it, and on its `main`, not released, the Go, `Count`.
- **What a parser was made of answers its maximum as each port keeps it.** Where neither
  `max_length` nor `length` is set, the Java's `maxLength()` and the TypeScript's
  `format.options.maxLength` answer the default, 16,777,216, and the Python's `parser.max_length` of
  1.0.0, and `fmt.max_length` of a format on its `main`, not released, answer `None`, since no
  option was set. Where `length` is set and `max_length` is not, the maximum is 134,217,728
  ([`conformance/cases/README.md`](../conformance/cases/README.md), The options), and there the
  Java's `maxLength()` and the TypeScript's `format.options.maxLength` answer 134,217,728, and the
  Python's `parser.max_length` and `fmt.max_length` answer `None`. On the Go's and the Rust's
  `main`, not released, a format's `MaxLength()` and `max_length()` answer 16,777,216 where neither
  is set, and 134,217,728 beside a `length`. Each parser admits the same texts. A Python parser or
  format given a `max_length` of 16 MiB answers 16,777,216, and is not equal to one given none. The
  Go's and the Rust's 1.0.0 have no name for what a parser was made of.

  Every port at 1.0.0 judges no maximum where `length` is set and `max_length` is not
  (ltr8-io/ltr8-bytes#58): it refuses a text of more than 134,217,728 octets for `length`, with the
  `length` as its bound, the Java's `maxLength()` answers an empty `OptionalLong`, and the
  TypeScript's `parser.options` holds no `maxLength`. The Java's `main`, not released, answers as
  the suite does since ltr8-io/ltr8-bytes-java#24, which puts a `BytesFormat` in place of
  `BytesParser`: `BytesFormat.maxLength()` answers 134,217,728 there, a `long`, and a write is held
  to the same maximum. The TypeScript's `main`, not released, answers as the suite does since
  ltr8-io/ltr8-bytes-typescript#20, which puts a `BytesFormat` in place of its parser:
  `format.options.maxLength` is 134,217,728 there, and a write is held to the same maximum. The
  Python's `main`, not released, answers as the suite does since ltr8-io/ltr8-bytes-python#14, which
  puts a `BytesFormat` in place of `BytesParser`: `fmt.max_length` still answers `None` there, and a
  write is held to the same maximum. The Go's `main`, not released, answers as the suite does since
  ltr8-io/ltr8-bytes-go#13, which puts a `Format` in place of `Parser`: `MaxLength()` answers
  134,217,728 there, an `int64`, and a write is held to the same maximum. So does the Rust's `main`,
  not released, since ltr8-io/ltr8-bytes-rust#12, which puts a `BytesFormat` in place of
  `BytesParser`: `max_length()` answers 134,217,728 there, a `u64`, and a write is held to the
  same maximum. It changes an answer that 1.0.0 gives, so it is a breaking change, in the next
  release of every port.
- **A write of octets that a port cannot hold is refused where they are made.** No format of the
  library has a writer's reason: every sequence of octets has a text, and a write is refused for an
  option of length alone ([`conformance/cases/README.md`](../conformance/cases/README.md), The
  writer's reasons). The octets a write is handed are a host's type, `byte[]` in the Java, of fewer
  than 2^31 octets, and a value that type cannot hold is no value the write is asked of. By the
  suite's rule a write of more octets than 128 MiB is refused for `max_length` under every option,
  which each port's own tests hold, since no case holds such a value; every port's `main` does so,
  not released.
- **A high surrogate followed by a low one may be two characters in Python.** A `str` there holds
  code points, so it can hold the two one after the other, beside the one character that they are in
  UTF-16. They are then two characters of three octets each, for the length and for a size. A Java
  `String` and a JavaScript string hold a pair alone, of one character and four octets. No case
  asks it, since the case format has no such text.

## Capability declarations

A port declares each capability of the suite it lacks, and skips the cases that mark it
([`conformance/cases/README.md`](../conformance/cases/README.md), The capabilities).

| Port       | Declares it lacks |
| ---------- | ----------------- |
| Java       | none              |
| TypeScript | `octets`: its reads take a string, and none takes octets |
| Python     | none on its `main`, not released, whose reads take a `str` or octets; its 1.0.0 lacks `octets`: its reads take a `str`, and bytes are a `TypeError` |
| Go         | `lone_surrogates`: its text is bytes, and a lone surrogate has none in UTF-8 |
| Rust       | `lone_surrogates`: its text is UTF-8 or bytes, and neither holds one |

No released port has the option `allow_missing_padding`. Every port's `main` has it, not
released, and each reader there reads this hub's commit `7fbb08b`, which marks the capability. The
Java's, the Python's, the Go's and the Rust's ask every case of it, those of octets among them, and
the TypeScript's asks every case of it that holds no octets. A port whose parser has no such option
declares that it lacks the capability, and skips those cases; it never asks one without the option.

Every port's pin on its `main`, not released, `7fbb08b`, holds the suite at version 3 of the case
format, and its reader reads version 3 alone. Version 3 marks three capabilities more. A port whose
write takes no options declares `write_options`, and skips the `value` cases that hold any option,
since no option of this library is a writer's. A port whose write's refusal carries no constraint
as data declares `write_reasons`, and one whose refusal for a length carries no count declares
`count`; these two skip no case. At version 3 the counts are these: `octets` marks 859 cases,
`lone_surrogates` 64, `write_options` 508, `write_reasons` 252, `count` 940 and
`allow_missing_padding` 985 (the README, The capabilities). Every port's `main` has a write under
every option and a count on its refusal, and declares none of the three. Of the suite at its pin,
the Java and the Python skip no case, the TypeScript skips the 859 cases of `octets`, and the Go and
the Rust skip the 64 of `lone_surrogates`.
