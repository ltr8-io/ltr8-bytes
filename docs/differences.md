# Where the ports differ on purpose

A difference between two ports is a defect in one of them unless it is listed here. An entry says
what differs, why, and whether it changes an answer: one that does has a rule in the conformance
suite, named in the entry, so that the suite expects it and nothing else.

One of them changes an answer: the Java's `DECODER`.

## Ones that change an answer

- **The Java port refuses a long base64 text as its host's decoder does.** For speed, it hands a
  base64 or base64url text of 24 characters or more that its options admit and whose length is
  right, held in a `String`, a `StringBuilder` or an array of octets, to `java.util.Base64`, and
  refuses a text that decoder refuses with the reason `DECODER`, which names no position, in place
  of the reason and the index a case states. In an array of octets it is a text of 64 octets or more
  as well, whose octets are a whole number of quanta as its characters are. Of the cases of octets,
  those are `no-utf8.base64.long.5`, `.6`, `.7` and `.9`, and the same four of base64url. The
  verdict is the case's, and every entry point that scans the text itself, a `CharBuffer`'s among
  them, gives the case's reason and index. The rule is the suite's allowance for a host's decoder,
  in [`conformance/cases/README.md`](../conformance/cases/README.md), The reasons.

## Ones that change no answer

- **What a text is differs, and with it what an index counts.** The Java reads a text, whose index
  counts UTF-16 units, and octets, whose index counts octets. The TypeScript reads a string, and
  counts UTF-16 units. The Python reads a `str`, and counts code points. The Go and the Rust have
  one read of a text and of octets, and count bytes. The number is the same in each where every
  character before the index is ASCII. It parts for base32's `PADDING` alone, which is judged before
  the characters that stand ahead of it: the text `éAAAAA==` is refused at 6 by the Java, the
  TypeScript and the Python, and at 7 by the Go and the Rust.
- **A refusal of length has no index, as each host says so.** It is -1 in the Java and the Go,
  absent in the TypeScript, and `None` in the Python and the Rust.
- **A part of a larger text is read as each language reads one.** In the Java, `from` and `to`, and
  in the Python, `pos` and `endpos`, give the part, and an index counts from the start of the whole
  text. The Go and the Rust take a slice, whose start an index counts from. The TypeScript has no
  read of a part.
- **The Go has an encoding that is none.** Every type there has a zero value, so a read or a write
  with the zero `Encoding`, or with the zero `Parser`, panics: it is a fault of the program, and no
  refusal of a text. The Java, the TypeScript, the Python and the Rust have no such value, and the
  TypeScript and the Python refuse a string that names none of the four.
- **Some entry points are not in every port**, and no answer of the suite needs one.
  - A read that answers nothing where it refuses: the Java, the TypeScript and the Python have one.
    The Go and the Rust answer an `error` and a `Result`.
  - Why a text is refused, without raising: the Python has no such read, and raises.
  - What a parser was made of: the Go and the Rust have no name for it.
  - The text written into a caller's array, and the counts of characters and of octets from a size:
    the Java alone has them.
- **What a parser was made of answers its maximum as each port keeps it.** Where neither
  `max_length` nor `length` is set, the Java's `maxLength()` and the TypeScript's
  `parser.options.maxLength` answer the default, 16,777,216, and the Python's `parser.max_length`
  answers `None`, since no option was set. Each parser admits the same texts. A Python parser given
  a `max_length` of 16 MiB answers 16,777,216, and is not equal to one given none.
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
| Python     | `octets`: its reads take a `str`, and bytes are a `TypeError` |
| Go         | `lone_surrogates`: its text is bytes, and a lone surrogate has none in UTF-8 |
| Rust       | `lone_surrogates`: its text is UTF-8 or bytes, and neither holds one |
