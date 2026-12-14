# The questions, and what each port calls them

A port is the same questions in its language's idiom. This is the map: a question in the first
column is asked of every port that has it, under the name its row gives, and an empty cell says
the port has no such entry point. A name a port adds or changes is added or changed here in the
same change. Before a port's first version its names are free; after it, a rename is a major
version.

The entry points are those the case format names, so that a port's reader asks each case through
every one its port has.

The names of the Java and the TypeScript are those of each port's first implementation. **The
columns of the Python, the Go and the Rust are a proposal**: none of the three is written. Each is a
start for the port's writer, who changes a name here where the language asks for another. What is
proposed beside the names is below, under What is proposed.

## The encodings

RFC 4648 has five encodings, and the library reads and writes four of them. The fifth, base32 with
the extended hex alphabet of section 7, `base32hex`, is not read.

| Question                         | Java                                      | TypeScript                           | Python, proposed | Go, proposed | Rust, proposed |
| -------------------------------- | ----------------------------------------- | ------------------------------------ | --- | --- | --- |
| One of the four encodings read   | `BytesEncoding`, an enum                  | `BytesEncoding`, one of four strings | `BytesEncoding`, one of four strings | `Encoding`, whose zero value is no encoding | `Encoding`, an enum |
| The four                         | `BASE64`, `BASE64URL`, `BASE32`, `BASE16` | the same four, as strings            | the same four in lower case, as strings: `"base64url"` | `Base64`, `Base64URL`, `Base32`, `Base16` | `Encoding::Base64`, `Base64Url`, `Base32`, `Base16` |
| All of them, in the RFC's order  | `BytesEncoding.values()`                  | `BYTES_ENCODINGS`, a frozen array    | `BYTES_ENCODINGS`, a tuple | `Encodings()`, a new slice | `Encoding::ALL`, a slice, `&'static [Encoding]` |
| Octets                           | `byte[]`                                  | `Uint8Array`, the host's             | `bytes`, the language's | `[]byte`, the language's | `Vec<u8>` answered and `&[u8]` taken, the language's |

## Reading and writing

| Question                                               | Java                                                         | TypeScript                                    | Python, proposed | Go, proposed | Rust, proposed |
| ------------------------------------------------------ | ------------------------------------------------------------ | --------------------------------------------- | --- | --- | --- |
| The octets of a text, raising a refusal                | `encoding.parse(text)`                                       | `parseBytes(text, encoding)`                  | `parse_bytes(text, encoding)` | `encoding.Parse(text)`, and an `error` | `encoding.parse(text)`, a `Result` |
| The octets of a text, or nothing where it is refused   | `encoding.tryParse(text)` → `Optional<byte[]>`               | `tryParseBytes(text, encoding)` → `undefined` | `try_parse_bytes(text, encoding)`, which answers `None` | | `.ok()` of the `Result`, the language's |
| Whether a text is of the encoding                      | `encoding.isValid(text)`                                     | `isValidBytes(text, encoding)`                | `is_valid_bytes(text, encoding)` | `encoding.Valid(text)` | `encoding.is_valid(text)`, which makes no octets |
| The same three of a text given as its octets           | `parse`, `tryParse`, `isValid` of `(byte[] text, from, to)`  |                                               | | `Parse(string(octets))`: a `string` holds any octets | `parse(octets)`, the same read |
| The same three of a range of a larger text             | `parse`, `tryParse`, `isValid` of `(text, from, to)`         |                                               | `pos` and `endpos` of every read, as the standard library's `re` takes them; an index counts from the whole text's start | a slice of the text, whose start an index counts from | a slice of the text, whose start an index counts from, or a slice of its bytes |
| Why and where a text is refused, without raising       | `parse(text, from, to, destination, offset, BytesRefusal)`   | `bytesRefusal(text, encoding)`, `parser.refusal(text)`: frozen data, or `undefined` | | the `error` of every read | the `Err` of every read |
| The text of octets, padded                             | `encoding.text(octets)`, and `text(octets, from, to)`        | `bytesText(octets, encoding)`                 | `bytes_text(octets, encoding)` | `encoding.Text(octets)` | `encoding.text(octets)` |
| The text written into a caller's array                 | `encoding.writeText(octets, from, to, destination, offset)`  |                                               | | | |
| How many characters that many octets are written in    | `encoding.textLength(count)` → `long`                        |                                               | | | |
| How many octets a text holds if it is of the encoding, from its size and padding, unread | `encoding.count(text, from, to)`, of octets too; -1 where those refuse it | | | | |

## A parser with lengths

| Question                                       | Java                                                            | TypeScript                                                | Python, proposed | Go, proposed | Rust, proposed |
| ---------------------------------------------- | --------------------------------------------------------------- | --------------------------------------------------------- | --- | --- | --- |
| The most octets, 16 MiB unless it or an exact number is set, and 128 MiB at most | `maxLength(n)` | `maxLength` | `max_length` | `MaxLength`, a field of `ParserOptions` | `max_length(n)` |
| The fewest octets, and the exact number        | `minLength(n)`, `length(n)`                                     | `minLength`, `length`                                     | `min_length`, `length` | `MinLength`, `Length` | `min_length(n)`, `length(n)` |
| A parser made from options                     | `encoding.parser().length(n).minLength(n).maxLength(n).build()` | `bytesParser(encoding, { length, minLength, maxLength })` | `BytesParser(encoding, length=..., min_length=..., max_length=...)`, each by keyword | `NewParser(encoding, ParserOptions{Length: new(32)})`, and an `error` | `BytesParser::builder(encoding)` ... `.build()`, a `Result` |
| The parser of an encoding with no option       | `BytesParser.BASE64` and three more                             | `bytesParser(encoding)`                                   | `BytesParser(encoding)` | `NewParser(encoding, ParserOptions{})` | `BytesParser::new(encoding)` |
| Its reads                                      | `parse`, `tryParse`, `isValid`, each of the forms above         | `parse`, `tryParse`, `isValid`, `refusal`                 | `parser.parse`, `parser.try_parse`, `parser.is_valid` | `parser.Parse`, `parser.Valid` | `parser.parse`, `parser.is_valid` |
| The option octets break, if any                | `parser.violation(octets)` → `Optional<Constraint>`             | `parser.violation(octets)` → a string or `undefined`      | `parser.violation(octets)`, a string or `None` | `parser.Violation(octets)`, a `Constraint` and whether there is one | `parser.violation(octets)`, an `Option<Constraint>` |
| What it was made of                            | `encoding()`, `length()`, `minLength()`, `maxLength()`          | `parser.encoding`, `parser.options`, frozen               | `parser.encoding`, `parser.length`, `parser.min_length`, `parser.max_length` | | |
| Options that admit nothing make no parser      | `IllegalArgumentException` from `build()`                       | `RangeError` from `bytesParser`, of the first reason      | `ValueError`, or `TypeError` for a wrong type | the `error` of `NewParser` | `BuildError` from `build()` |
| Why options admit nothing                      | the message of that exception                                   | `bytesOptionViolations(options)` → every reason, in order: a `BytesOptionViolation`, whose `rule` is a `BytesOptionRule` | the message of that exception | the message of that `error` | the message of that `BuildError` |

## A refusal

| Question                                 | Java                                                      | TypeScript                                    | Python, proposed | Go, proposed | Rust, proposed |
| ---------------------------------------- | --------------------------------------------------------- | --------------------------------------------- | --- | --- | --- |
| Text that is not of the encoding         | `BytesSyntaxException`, an `IllegalArgumentException`     | `BytesSyntaxError`, a `SyntaxError`           | `BytesSyntaxError` | `*ParseError` | `BytesError::Syntax` |
| Why                                      | `exception.reason()`                                      | `error.reason`, one of four strings           | `error.reason`, whose type is `Reason` | `Reason` | `reason`, a `Reason` |
| The reasons                              | `LENGTH`, `CHARACTER`, `PADDING`, `TRAILING`, `DECODER`   | the first four                                | the first four, as strings | `ReasonLength`, `ReasonCharacter`, `ReasonPadding`, `ReasonTrailing`, whose text is the suite's | `Length`, `Character`, `Padding`, `Trailing` |
| Where                                    | `exception.index()`, `-1` for a refusal of length         | `error.index`, absent for a refusal of length | `error.index`, `None` for a refusal of length | `Index`, -1 for a refusal of length | `index`, an `Option<usize>` |
| Octets of a number the options refuse    | `BytesConstraintException`, an `IllegalArgumentException` | `BytesConstraintError`, a `RangeError`        | `BytesConstraintError` | `*ConstraintError` | `BytesError::Constraint` |
| Which option, and the number of octets counted from the text's size | `exception.constraint()`, `exception.count()`             | `error.constraint`, `error.count`             | `error.constraint`, whose type is `Constraint`, and `error.count` | `Constraint` and `Count` | `constraint`, a `Constraint`, and `count` |
| The three options                        | `MIN_LENGTH`, `MAX_LENGTH`, `LENGTH`                      | the same three, as strings                    | the same three, as strings | `MinLength`, `MaxLength`, `Length`, each the field's name as text | `MinLength`, `MaxLength`, `Length` |
| A refusal answered without raising       | `BytesRefusal`: `syntax`, `decoder`, `constraint`; `throwing()` raises as `parse` does | `BytesRefusal`: a `BytesSyntaxRefusal` or a `BytesConstraintRefusal` | | | |

The reason and the index are the same in every port, but for `DECODER`, the Java's difference
[`differences.md`](differences.md) lists. The message, the text quoted and the cause are each
port's own.

Either refusal is a `BytesError`, a `ValueError`, in the Python as proposed.

## What is proposed

The types are decided: each port takes its language's bytes and text. The rest is proposed.

**What the host answers rightly, and what it does not.** Each host's decoder was asked the 2,572
texts of the suite that have no options and no lone surrogate, and then every text of up to 8
characters, or 10 in Go, made of two of the alphabet's, a line feed, and `=` or a space. Python was
run at 3.11 to 3.15, and Go at 1.27.5.

| Question | Python | Go | Rust |
| --- | --- | --- | --- |
| Reading base64 | `binascii.a2b_base64(text, strict_mode=True)` is right at 3.12.16 and in the newer lines. At 3.11.18 it takes padding that follows a whole quantum, `TWFu====`, so the port refuses a text that ends in three `=` first, at every version | `base64.StdEncoding` skips a line feed and a carriage return anywhere, and is right for a text that has neither | none |
| Reading base64url | no: `urlsafe_b64decode` skips what it does not know, and takes `+` and `/` | `base64.URLEncoding`, as base64 | none |
| Reading base32 | `base64.b32decode` is right | `base32.StdEncoding` skips the same two, and takes a `=` too few, `AAAAAAA=A`; it is right for a text of whole quanta that has neither | none |
| Reading base16 | `binascii.unhexlify` is right; `bytes.fromhex` skips spaces | `hex.DecodeString` is right | none |
| Writing each | right, with `bytes.hex` for base16 | right | none |
| Why and where it refuses | no | no: `CorruptInputError` has another index in 21 of 499 refusals, and no reason | none |

**A port that reads by its host's decoder refuses by its own scan.** It judges the size and the
options, hands the text over, and where the host refuses, it scans the text for the reason and the
index. So it gives the suite's answer for every text, and takes no allowance for a host's decoder:
none of the three is to have a `DECODER`. A host's decoder is worth its place where a measurement
says so, and the port's scan alone answers as well.

**The `host-decoders` family holds what they take.** Four line feeds in a text of base64, or eight
in one of base32, leave its length whole, and the Go's decoder skips them. A port that handed its
texts to it and looked no further fails those cases.

**The Python.**

- It is imported as `ltr8.bytes`, and no example binds the name `bytes`, which is the language's.
- A text is a `str`, and an index counts code points. No read takes `bytes`, which is a `TypeError`.
  The port declares that it lacks `octets`. It asks the cases of a lone surrogate, since a `str`
  holds one.
- The size of a text is the octets of its UTF-8. `len(text)` is that number where `text.isascii()`,
  which reads no character of the text. Any other text is refused, for its size or its form, so only
  a refused one is encoded to be counted, and `"surrogatepass"` counts a lone surrogate as three.
- An option is unset where it is `None`, and a 0 is set. A `bool` is no number here: it is a
  `TypeError`.
- `bytes_text` takes `bytes`, `bytearray` and `memoryview`.

**The Go.**

- A text is a `string`, which holds any bytes, and an index counts bytes. One read serves a text and
  its octets. The port declares that it lacks `lone_surrogates`.
- An option is a `*int`, unset where it is `nil`, since 0 is a number that a caller sets. Go 1.26
  writes one as `new(32)`.
- A refused text gives a `nil` slice and an `error`. The empty text gives an empty slice that is not
  `nil`.
- The zero value of `Parser` has no encoding, and refuses to read: it has no default to fall back
  on.
- The package is `octets`, in the module `github.com/ltr8-io/ltr8-bytes-go`:
  `octets.Base64.Parse(text)`. Its caller often imports the standard library's `bytes` too, and of
  two packages named `bytes` one has to be renamed at each import.

**The Rust.**

- A text is anything that gives its bytes, a `str` or bytes that may be no UTF-8, and an index
  counts bytes. One read serves both. The port declares that it lacks `lone_surrogates`.
- The standard library has no base encoding, and the exception for a crate is for a value and not
  for a decoder. So the port reads and writes each by itself.
- An option is a `usize`, unset where the builder is not given it. It cannot be given the 12 the
  suite states below zero; the contract's section The options says what the reader does with them.
- `Encoding::ALL` is a slice and no array. An array's length is in its type, so a fifth encoding
  would break the callers who name that type.
- The crate needs `alloc` alone.
