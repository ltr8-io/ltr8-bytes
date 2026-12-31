# The questions, and what each port calls them

A port is the same questions in its language's idiom. This is the map: a question in the first
column is asked of every port that has it, under the name its row gives, and an empty cell says
the port has no such entry point. A name a port adds or changes is added or changed here in the
same change. Before a port's first version its names are free; after it, a rename is a major
version.

The entry points are those the case format names, so that a port's reader asks each case through
every one its port has. Its writes are among them: a write of octets through each write of the
format made with a case's options, the write of a text and the check of a write. A refused write is
held to its constraint and its count, the octets given, with the refusal a read of the same text
gives: no format has a writer's reason
([`../conformance/cases/README.md`](../conformance/cases/README.md), A write).

The names are those of 1.0.0, which every port has released. Every port's `main`, not released,
holds a format in place of its parser: the Java's since ltr8-io/ltr8-bytes-java#24, the
TypeScript's since ltr8-io/ltr8-bytes-typescript#20, the Python's since
ltr8-io/ltr8-bytes-python#14, the Go's since ltr8-io/ltr8-bytes-go#13 and the Rust's since
ltr8-io/ltr8-bytes-rust#12. Their names are under A format, and the rows below that name a port's
`main` say what became of each. What goes with the names of the Python, the Go and the Rust is
below, under Beside the names.

## The encodings

RFC 4648 has five encodings, and the library reads and writes four of them. The fifth, base32 with
the extended hex alphabet of section 7, `base32hex`, is not read.

| Question                         | Java                                      | TypeScript                           | Python | Go | Rust |
| -------------------------------- | ----------------------------------------- | ------------------------------------ | --- | --- | --- |
| One of the four encodings read   | `BytesEncoding`, an enum                  | `BytesEncoding`, one of four strings | `BytesEncoding`, one of four strings | `Encoding`, whose zero value is no encoding. On the Go's `main`, not released, the zero value in `Options` is the option not set, and the format reads base64 | `Encoding`, an enum |
| The four                         | `BASE64`, `BASE64URL`, `BASE32`, `BASE16` | the same four, as strings            | the same four in lower case, as strings: `"base64url"` | `Base64`, `Base64URL`, `Base32`, `Base16` | `Encoding::Base64`, `Base64Url`, `Base32`, `Base16` |
| Its name, as text                | `encoding.name()`, the enum's: `BASE64URL` | the value itself: `'BASE64URL'`      | the value itself: `"base64url"` | `encoding.String()`: `base64url`, and `Encoding(0)` for the zero value | |
| All of them, in the RFC's order  | `BytesEncoding.values()`                  | `BYTES_ENCODINGS`, a frozen array    | `BYTES_ENCODINGS`, a tuple | `Encodings()`, a new slice | `Encoding::ALL`, a slice, `&'static [Encoding]` |
| Octets                           | `byte[]`                                  | `Uint8Array`, the host's             | `bytes`, the language's | `[]byte`, the language's | `Vec<u8>` answered and `&[u8]` taken, the language's |

## Reading and writing

| Question                                               | Java                                                         | TypeScript                                    | Python | Go | Rust |
| ------------------------------------------------------ | ------------------------------------------------------------ | --------------------------------------------- | --- | --- | --- |
| The octets of a text, raising a refusal                | `encoding.parse(text)`. On the Java's `main`, not released, removed: `format.readBytes(text)` (A format) | `parseBytes(text, encoding)`. On the TypeScript's `main`, not released, removed: `format.read(text)` (A format) | `parse_bytes(text, encoding)`. On the Python's `main`, not released, removed: `fmt.read(text)` (A format) | `encoding.Parse(text)`, and an `error`. On the Go's `main`, not released, removed: `format.Parse(text)` (A format) | `encoding.parse(text)`, a `Result`. On the Rust's `main`, not released, removed: `format.read(text)` (A format) |
| The octets of a text, or nothing where it is refused   | `encoding.tryParse(text)` → `Optional<byte[]>`. On the Java's `main`, not released, removed: `format.tryReadBytes(text)` | `tryParseBytes(text, encoding)` → `undefined`. On the TypeScript's `main`, not released, removed: `format.tryRead(text)` | `try_parse_bytes(text, encoding)`, which answers `None`. On the Python's `main`, not released, removed: `fmt.try_read(text)` | On the Go's `main`, not released, `format.TryParse(text)`, which answers `false` | `.ok()` of the `Result`, the language's. On the Rust's `main`, not released, `format.try_read(text)` → an `Option` too |
| Whether a text is of the encoding                      | `encoding.isValid(text)`. On the Java's `main`, not released, removed: `format.isValid(text)` | `isValidBytes(text, encoding)`. On the TypeScript's `main`, not released, removed: `format.isValid(text)` | `is_valid_bytes(text, encoding)`. On the Python's `main`, not released, removed: `fmt.is_valid(text)` | `encoding.Valid(text)`. On the Go's `main`, not released, removed: `format.Valid(text)` | `encoding.is_valid(text)`, which makes no octets. On the Rust's `main`, not released, removed: `format.is_valid(text)`, the same |
| The same three of a text given as its octets           | `parse`, `tryParse`, `isValid` of `(byte[] text, from, to)`. On the Java's `main`, not released, removed: the same reads of a format, of `(byte[] text, from, to)` |                                               | On the Python's `main`, not released, the reads of a format, of `bytes`, a `bytearray` or a C-contiguous `memoryview` of bytes, whose index counts octets | `Parse(string(octets))`: a `string` holds any octets. On the Go's `main`, not released, the reads of a format whose name ends `Bytes`, of `(octets, from, to)`, judged where they are, whose index counts octets from the array's start | `encoding.parse(octets)`, the same read. On the Rust's `main`, not released, `format.read(octets)`, the same read |
| The same three of a range of a larger text             | `parse`, `tryParse`, `isValid` of `(text, from, to)`. On the Java's `main`, not released, removed: the same reads of a format, of `(text, from, to)` | On the TypeScript's `main`, not released, the reads of a format, of `(text, from, to)`, `from` and `to` each optional; an index counts from the whole text's start | `pos` and `endpos` of every read, as the standard library's `re` takes them; an index counts from the whole text's start | a slice of the text, whose start an index counts from. On the Go's `main`, not released, also the reads of a format whose name ends `Range`, of `(text, from, to)`; an index counts from the whole text's start | a slice of the text, whose start an index counts from, or a slice of its bytes |
| Why and where a text is refused, without raising       | a parser built with `encoding.parser()…reading(value, refusal)`, a `BytesRefusal<T>`: every read of it answers through the refusal. On the Java's `main`, not released, `BytesParser` and `BytesRefusal` are removed: a format built with a `ReadRefusal` | `bytesRefusal(text, encoding)`, `parser.refusal(text)`: frozen data, or `undefined`. On the TypeScript's `main`, not released, removed: a format made with a `readRefusal` (A format) | On the Python's `main`, not released, a format made with a `read_refusal` (A format) | the `error` of every read. On the Go's `main`, not released, a format made with a `ReadRefusal` too (A format) | the `Err` of every read |
| The value a read makes, the caller's own              | `BytesValue<T>`, given to `Builder.reading`; `BytesValue.octets()` is the default, the array the octets are in. On the Java's `main`, not released, `BytesValue<T>` is given at the read, to `readValue`, and `BytesValue.octets()` is removed | On the TypeScript's `main`, not released, a `BytesValue<T>`, handed a new array of the octets, its start and its end, given at the read, to `readValue` | On the Python's `main`, not released, a function handed new `bytes` of the octets, given at the read, to `read_value` | On the Go's `main`, not released, a function handed the octets, given at the read, to `ParseValue(format, text, value)` and its forms | On the Rust's `main`, not released, a function handed the `Vec<u8>` of the octets, given at the read, to `format.read_value(text, value)` |
| The octets written into a caller's array              | `parser.parse(text, from, to, destination, offset)`, of `byte[]` text too, answering the value function's value of `[offset, offset + count)`. On the Java's `main`, not released, removed: `format.read(destination, offset, text, from, to)`, which answers the index after the octets | | | On the Go's `main`, not released, `format.ParseInto(dst, text)`, of a range and of octets too, which answers the number of octets written | On the Rust's `main`, not released, `format.read_into(octets, text)`, which appends the octets to a caller's `Vec<u8>` |
| The text of octets, padded                             | `encoding.text(octets)`, and `text(octets, from, to)`. On the Java's `main`, not released, removed: `format.write(sink, octets)`, and `write(sink, octets, from, to)`, into a `StringBuilder` | `bytesText(octets, encoding)`. On the TypeScript's `main`, not released, removed: `format.write(octets)`, and `writeParts(octets, from, to)`, each answering a `string` | `bytes_text(octets, encoding)`. On the Python's `main`, not released, removed: `fmt.write(octets)`, answering a `str`, with no write by parts | `encoding.Text(octets)`. On the Go's `main`, not released, removed: `format.Append(dst, octets)`, appended to a `[]byte` | `encoding.text(octets)`. On the Rust's `main`, not released, removed: `format.write(sink, octets)`, appended to a `String` or a `Vec<u8>` |
| The text written into a caller's array                 | `encoding.writeText(octets, from, to, destination, offset)`. On the Java's `main`, not released, removed: `format.write(destination, offset, octets, from, to)` |                                               | | | |
| How many characters that many octets are written in    | `encoding.textLength(count)` → `long`. On the Java's `main`, not released, kept |                                               | | | |
| How many octets a text holds if it is of the encoding, from its size and padding, unread | `encoding.count(text, from, to)`, of octets too; -1 where those refuse it. On the Java's `main`, not released, `format.count(text, from, to)` too, which counts under the format's `allowMissingPadding` | | | On the Go's `main`, not released, `format.Count(text)`, `CountRange` and `CountBytes`, of octets too, `false` where those refuse it, which count under the format's `AllowMissingPadding` | |

## A parser with lengths

| Question                                       | Java                                                            | TypeScript                                                | Python | Go | Rust |
| ---------------------------------------------- | --------------------------------------------------------------- | --------------------------------------------------------- | --- | --- | --- |
| The most octets, 128 MiB at most: 16 MiB where unset, or 128 MiB where an exact number is set | `maxLength(n)`. On the Java's `main`, not released, of `BytesFormat.Builder` | `maxLength`. On the TypeScript's `main`, not released, of the options of `bytesFormat` | `max_length`. On the Python's `main`, not released, a keyword of `BytesFormat` | `MaxLength`, a field of `ParserOptions`. On the Go's `main`, not released, of `Options`, an `*int64` | `max_length(n)`. On the Rust's `main`, not released, of `BytesFormatBuilder`, a `u64` |
| The fewest octets, and the exact number        | `minLength(n)`, `length(n)`. On the Java's `main`, not released, of `BytesFormat.Builder` | `minLength`, `length`. On the TypeScript's `main`, not released, of the options of `bytesFormat` | `min_length`, `length`. On the Python's `main`, not released, keywords of `BytesFormat` | `MinLength`, `Length`. On the Go's `main`, not released, of `Options`, each an `*int64` | `min_length(n)`, `length(n)`. On the Rust's `main`, not released, of `BytesFormatBuilder`, each a `u64` |
| A parser made from options                     | `encoding.parser().length(n).minLength(n).maxLength(n)` … `reading(value, refusal)` … `build()` → `BytesParser<T>`; without `reading`, a `BytesParser<byte[]>`. On the Java's `main`, not released, removed: `BytesFormat.builder().encoding(e).length(n).minLength(n).maxLength(n)` … `build()` (A format) | `bytesParser(encoding, { length, minLength, maxLength })`. On the TypeScript's `main`, not released, removed: `bytesFormat({ encoding, length, minLength, maxLength })` (A format) | `BytesParser(encoding, length=..., min_length=..., max_length=...)`, each option by keyword. On the Python's `main`, not released, removed: `BytesFormat(encoding=..., length=..., min_length=..., max_length=...)`, the encoding by keyword too (A format) | `NewParser(encoding, ParserOptions{Length: new(32)})`, and an `error`. On the Go's `main`, not released, removed: `NewFormat(Options{Encoding: e, Length: new(int64(32))})` → `*Format`, and an `error` (A format) | `BytesParser::builder(encoding).length(n).min_length(n).max_length(n).build()`, a `Result`. On the Rust's `main`, not released, removed: `BytesFormat::builder().encoding(e).length(n).min_length(n).max_length(n).build()`, a `Result` (A format) |
| The parser of an encoding with no option       | `BytesParser.BASE64` and three more, each a `BytesParser<byte[]>`. On the Java's `main`, not released, removed: `BytesFormat.STANDARD`, base64, and `BytesFormat.builder().encoding(e).build()` | `bytesParser(encoding)`. On the TypeScript's `main`, not released, removed: `STANDARD_BYTES_FORMAT`, base64, and `bytesFormat({ encoding })` | `BytesParser(encoding)`. On the Python's `main`, not released, removed: `BytesFormat.STANDARD`, base64, and `BytesFormat(encoding=e)` | `NewParser(encoding, ParserOptions{})`, and an `error`. On the Go's `main`, not released, removed: `Standard`, base64, `StandardBase64URL`, `StandardBase32` and `StandardBase16`, and `NewFormat(Options{Encoding: e})` | `BytesParser::new(encoding)`. On the Rust's `main`, not released, removed: `BytesFormat::STANDARD`, base64, and `BytesFormat::new(encoding)` |
| Its reads                                      | `parse` → `T`, `tryParse` → `Optional<T>`, `isValid`, each of the forms above, and `parse(text, from, to, destination, offset)`, of octets too. On the Java's `main`, not released, removed: the format's reads (A format) | `parse`, `tryParse`, `isValid`, `refusal`. On the TypeScript's `main`, not released, removed: the format's reads (A format) | `parser.parse`, `parser.try_parse`, `parser.is_valid`, each with `pos` and `endpos`. On the Python's `main`, not released, removed: the format's reads (A format) | `parser.Parse`, `parser.Valid`. On the Go's `main`, not released, removed: the format's reads (A format) | `parser.parse`, `parser.is_valid`. On the Rust's `main`, not released, removed: the format's reads (A format) |
| The option octets break, if any                | `parser.violation(octets)` → `Optional<Constraint>`. On the Java's `main`, not released, removed, and a format has none: `isWritable(octets)` says whether a write would succeed, and a refused write names the constraint | `parser.violation(octets)` → a string or `undefined`. On the TypeScript's `main`, not released, removed, and a format has none: `isWritable(octets)` says whether a write would succeed, and a refused write names the constraint | `parser.violation(octets)`, a string or `None`. On the Python's `main`, not released, removed, and a format has none: `fmt.is_writable(octets)` says whether a write would succeed, and a refused write names the constraint | `parser.Violation(octets)`, a `Constraint` and whether there is one. On the Go's `main`, not released, removed, and a format has none: `format.Writable(octets)` says whether a write would succeed, and a refused write names the constraint | `parser.violation(octets)`, an `Option<Constraint>`. On the Rust's `main`, not released, removed, and a format has none: `format.is_writable(octets)` says whether a write would succeed, and a refused write names the constraint |
| Base64 and base64url whose last quantum's padding is absent or short, off where unset: proposed in ltr8-io/ltr8-bytes#55 | `BytesFormat.Builder.allowMissingPadding(boolean)`, and `BytesFormat.allowMissingPadding()`, whether it is set: on the Java's `main`, not released | `allowMissingPadding` of the options of `bytesFormat`, and `format.options.allowMissingPadding`, whether it is set: on the TypeScript's `main`, not released | `allow_missing_padding`, a keyword of `BytesFormat`, and `fmt.allow_missing_padding`, whether it is set: on the Python's `main`, not released | `AllowMissingPadding`, a field of `Options`, and `format.AllowMissingPadding()`, whether it is set: on the Go's `main`, not released | `allow_missing_padding(b)` of `BytesFormatBuilder`, and `format.allow_missing_padding()`, whether it is set: on the Rust's `main`, not released |
| What it was made of                            | `encoding()`, `length()`, `minLength()`, `maxLength()`. On the Java's `main`, not released, a format's, whose `minLength()` and `maxLength()` answer a `long` (A format) | `parser.encoding`, `parser.options`, frozen. On the TypeScript's `main`, not released, `format.options`, frozen, the encoding among them (A format) | `parser.encoding`, `parser.length`, `parser.min_length`, `parser.max_length`. On the Python's `main`, not released, a format's, whose `min_length` answers 0 where unset (A format) | On the Go's `main`, not released, a format's, whose `MinLength()` and `MaxLength()` answer an `int64` (A format) | On the Rust's `main`, not released, a format's, whose `min_length()` and `max_length()` answer a `u64` (A format) |
| Options that admit nothing make no parser      | `IllegalArgumentException` from `build()`. On the Java's `main`, not released, the same, from `BytesFormat.Builder.build()` | `RangeError` from `bytesParser`, of the first reason. On the TypeScript's `main`, not released, the same, from `bytesFormat` | `ValueError`, or `TypeError` for a wrong type. On the Python's `main`, not released, the same, from `BytesFormat` | the `error` of `NewParser`. On the Go's `main`, not released, the same, of `NewFormat` | `BuildError` from `build()`. On the Rust's `main`, not released, the same, from `BytesFormatBuilder::build()` |
| Why options admit nothing                      | the message of that exception                                   | `bytesOptionViolations(options)` → every reason, in order: a `BytesOptionViolation`, whose `rule` is a `BytesOptionRule`. On the TypeScript's `main`, not released, of a format's options, `encoding` among them | the message of that exception | the message of that `error` | the message of that `BuildError` |

## A format

A format reads and writes the octets of one encoding under one set of options. Every port's `main`
has one, not released, in place of its parser: the Java's (ltr8-io/ltr8-bytes-java#24), the
TypeScript's (ltr8-io/ltr8-bytes-typescript#20), the Python's (ltr8-io/ltr8-bytes-python#14), the
Go's (ltr8-io/ltr8-bytes-go#13) and the Rust's (ltr8-io/ltr8-bytes-rust#12).

| Question | Java's `main`, not released | TypeScript's `main`, not released | Python's `main`, not released | Go's `main`, not released | Rust's `main`, not released |
| --- | --- | --- | --- | --- | --- |
| A format made from options | `BytesFormat.builder().encoding(e).length(n).minLength(n).maxLength(n).allowMissingPadding(b).readRefusal(r).writeRefusal(w).build()` → `BytesFormat`; `BytesFormat.STANDARD`, base64 of no option | `bytesFormat({ encoding, length, minLength, maxLength, allowMissingPadding, readRefusal, writeRefusal })` → `BytesFormat`, each option optional; `STANDARD_BYTES_FORMAT`, base64 of no option | `BytesFormat(encoding=e, length=n, min_length=n, max_length=n, allow_missing_padding=b, read_refusal=r, write_refusal=w)` → `BytesFormat`, each option by keyword; `BytesFormat.STANDARD`, base64 of no option | `NewFormat(Options{Encoding: e, MinLength: n, MaxLength: n, Length: n, AllowMissingPadding: b, ReadRefusal: r, WriteRefusal: w})` → `*Format`, and an `error`, each field optional and each number an `*int64`; `Standard`, base64 of no option, and `StandardBase64URL`, `StandardBase32` and `StandardBase16` | `BytesFormat::builder().encoding(e).length(n).min_length(n).max_length(n).allow_missing_padding(b).build()` → a `Result` of a `BytesFormat`, each setter optional and `const`; `BytesFormat::STANDARD`, base64 of no option, and `BytesFormat::new(e)`, an encoding with no option |
| Options that admit nothing make no format | `IllegalArgumentException` from `build()` | `RangeError` from `bytesFormat`, in the words of the first of `bytesOptionViolations`, or `TypeError` for an option of the wrong type | `ValueError` from `BytesFormat`, or `TypeError` for an option of the wrong type or a refusal that lacks a method | an `error` from `NewFormat`, beside a nil `*Format` | `BuildError` from `build()` |
| What it was made of | `encoding()`; `length()`, an `OptionalLong`; `minLength()` and `maxLength()`, each a `long` as it holds: 0, and 16,777,216 or 134,217,728 beside a `length`, where unset; `allowMissingPadding()`; and `maxLengthCeiling()`, a `long`, 134,217,728, the greatest `maxLength` the builder takes | `format.options`, frozen: `encoding`; `length`, absent where unset; `minLength` and `maxLength`, each a `number` as it holds: 0, and 16,777,216 or 134,217,728 beside a `length`, where unset; `allowMissingPadding` | `fmt.encoding`; `fmt.length`, `None` where unset; `fmt.min_length`, an `int`, 0 where unset; `fmt.max_length`, an `int`, or `None` where unset, beside a `length` too; `fmt.allow_missing_padding` | `Encoding()`; `Length()`, an `int64` and `false` where unset; `MinLength()` and `MaxLength()`, each an `int64` as it holds: 0, and 16,777,216 or 134,217,728 beside a `Length`, where unset; `AllowMissingPadding()` | `encoding()`; `length()`, an `Option<u64>`; `min_length()` and `max_length()`, each a `u64` as it holds: 0, and 16,777,216 or 134,217,728 beside a `length`, where unset; `allow_missing_padding()` |
| The octets of a text | `readBytes`, `readValue` with a `BytesValue<T>`, `readString`, the text as given, and `read(destination, offset, text)` into a caller's array; each of a `CharSequence`, a range of one, or a range of ASCII octets | `read`, `readValue` with a `BytesValue<T>`, `readString`, the text as given; each of a `string` or a range of one; no read of octets, and none into a caller's array | `read`, `read_value` with a function handed the `bytes`, `read_str`, the text as given; each of a `str`, of octets, `bytes`, a `bytearray` or a C-contiguous `memoryview` of bytes, or of a range of either by `pos` and `endpos`; none into a caller's array | `Parse`, `ParseValue(format, text, value)` with a function handed the octets, `ParseString`, the text as given, and `ParseInto(dst, text)` into a caller's array; each of a `string`, of a range of one by the form whose name ends `Range`, or of a range of octets by the form whose name ends `Bytes` | `read`, `read_value` with a function handed the `Vec<u8>`, `read_str`, the text as given, borrowed, and `read_into`, which appends the octets to a caller's `Vec<u8>`; each of anything that gives its bytes, a `str` or octets, a range of either a slice of it |
| The same, or nothing where it is refused | `tryReadBytes`, `tryReadValue`, `tryReadString`, `tryRead` → an `OptionalInt` | `tryRead`, `tryReadValue`, `tryReadString` → `undefined` | `try_read`, `try_read_value`, `try_read_str` → `None` | `TryParse`, `TryParseValue`, `TryParseString`, `TryParseInto`, and their forms, each answering `false` | `try_read`, `try_read_value`, `try_read_str` → `None`, and `try_read_into` → `false` |
| Whether a text is of the format | `isValid`, of the same three | `isValid`, of a text or a range of one | `is_valid`, of the same | `Valid`, `ValidRange` and `ValidBytes` | `is_valid`, of the same |
| The text of octets, padded, under `allowMissingPadding` too | `write(StringBuilder, byte[])`, and by parts `write(StringBuilder, byte[], from, to)` | `write(octets)` → `string`, and by parts `writeParts(octets, from, to)` | `write(octets)` and `write_value(octets)` → `str`; no write by parts | `Append(dst, octets)`, which answers `dst` with the text appended; a part of the octets is a slice of them | `write(sink, octets)`, appended to a `String` or a `Vec<u8>`, each a `Sink`; a part of the octets is a slice of them |
| The text written into a caller's array | `write(destination, offset, octets, from, to)`, which answers the index after the text | | |  |  |
| A text written as given, where the read admits it | `write(StringBuilder, String)`, refused as its read is | `writeString(text)`, refused as its read is | `write_str(text)`, refused as its read is | `AppendString(dst, text)`, refused as its read is | `write_str(sink, text)`, refused as its read is |
| Whether a write would succeed | `isWritable(byte[])`, `isWritable(byte[], from, to)`, `isWritable(CharSequence)` | `isWritable(octets)`, `isWritableParts(octets, from, to)`, `isWritableString(text)`, `false` for what is no `Uint8Array` or no string | `is_writable(octets)`, `is_writable_value(octets)`, `is_writable_str(text)`; an argument of a wrong type is a `TypeError` | `Writable(octets)` and `WritableString(text)` | `is_writable(octets)` and `is_writable_str(text)` |
| A refused read or write, as the caller's exception | `BytesFormat.ReadRefusal`, `syntax` and `length`, each handed the text read and the format; `BytesFormat.WriteRefusal`, `syntax` of a `String` written, handed the caller's text, and `length`, handed the format, the constraint, the count and the bound and nothing of the octets; `throwing()` of each, the library's own | `readRefusal`, a `BytesReadRefusal`, `syntax` and `length`, each handed the text read, the range and the format; `writeRefusal`, a `BytesWriteRefusal`, `syntax` of a text written, handed the caller's text, and `length`, handed the format, the constraint, the count and the bound and nothing of the octets; `BYTES_READ_REFUSAL` and `BYTES_WRITE_REFUSAL`, the library's own | `read_refusal`, a `BytesFormat.ReadRefusal`, `syntax` and `length`, each handed the very text read, the range and the format; `write_refusal`, a `BytesFormat.WriteRefusal`, `syntax` of `write_str`, handed the caller's text, and `length`, handed the format, the constraint, the count and the bound and nothing of the octets; each method called by position, answering the exception to raise; `BytesFormat.DEFAULT_READ_REFUSAL` and `DEFAULT_WRITE_REFUSAL`, the library's own | `ReadRefusal`, an interface: `Syntax` and `Length`, each handed the very string read, or of a `[]byte` the array up to the range's end as a new string, the range and the format; `WriteRefusal`: `Syntax` of `AppendString`, handed the caller's text, and `Length`, handed the format, the constraint, the count and the bound and nothing of the octets; nil for the library's own | none: a caller makes an error of its own from the library's with `map_err`, at the call, where it holds the text |
| The refusal of a write for a length | `BytesConstraintException`, as a read's: `constraint()`, `count()`, a `long`, the octets given, and `bound()` | `BytesConstraintError`, as a read's: `constraint`, `count`, a `number`, the octets given, and `bound` | `BytesConstraintError`, as a read's: `constraint`, `count`, an `int`, the octets given, and `bound` | `*ConstraintError`, as a read's: `Constraint`, `Count`, an `int64`, the octets given, and `Bound` | `BytesParserError::Length`, as a read's: `constraint`, `count`, a `u64`, the octets given, and `bound` |

A write is refused where the format's read would refuse the text it would write: for a length alone,
with the octets given as its count, since every sequence of octets has a text. A refused write
leaves its sink and its array as they were. A destination without room is an
`IndexOutOfBoundsException` in the Java, which is no refusal of the library. The TypeScript's write
answers a string, and a refused one answers nothing. What it takes as octets is a `Uint8Array` as
the host made it, of any realm and whatever its prototype; a typed array of another kind is a
`TypeError`. The Python's write answers a `str`, and a refused one answers nothing. It takes
`bytes`, a `bytearray` or a `memoryview` of any layout, and a subclass of `bytes` or `bytearray` by
the octets it holds; any other type is a `TypeError`. The Go's write appends to the caller's
`[]byte`, and a refused one answers it unchanged, with nothing written into its spare capacity. A
read into a `dst` too short for the octets of a text it reads panics in the Go, before anything is
written, which is no refusal of the library. The Rust's write appends to a `String` or a
`Vec<u8>`, and a refused one appends nothing.

A value function may not answer null, and a read through one never takes a null for a refusal
(`docs/project-model.md` of ltr8-io-standards, A format, The reads). The Java's `readValue` and
`tryReadValue`, of a text, a range and octets, throw a `NullPointerException` whose message is `the
value function answered null`; its 1.0.0's `parse` answered the null, and its `tryParse` answered it
empty, as a refusal. The TypeScript's `readValue` and `tryReadValue` throw a `TypeError` for a
function that answers `null` or `undefined`, and the Python's `read_value` and `try_read_value` one
for `None`. A text refused calls no function, and its quiet read answers nothing. The Go and the
Rust tell a value from a refusal by their types: the Go's `ParseValue` answers a `nil` the function
made with a `nil` error, and `TryParseValue` with `true`; the Rust's `read_value` answers a `None`
the function made as `Ok(None)`, and `try_read_value` as `Some(None)`.

The Java's `BytesFormat` answers its ceiling, `maxLengthCeiling()`, a `long`: 134,217,728, the
greatest `maxLength` the builder takes, in every encoding. A `MAX_LENGTH` refusal whose `bound()` is
the format's `maxLengthCeiling()` cannot be moved by raising the option (`docs/limits.md` of
ltr8-io-standards, The limits). The TypeScript's, the Python's, the Go's and the Rust's formats
answer no ceiling of their own.

## A refusal

| Question                                 | Java                                                      | TypeScript                                    | Python | Go | Rust |
| ---------------------------------------- | --------------------------------------------------------- | --------------------------------------------- | --- | --- | --- |
| Text that is not of the encoding         | `BytesSyntaxException`, an `IllegalArgumentException`     | `BytesSyntaxError`, a `SyntaxError`           | `BytesSyntaxError` | `*SyntaxError` | `BytesParserError::Syntax` |
| Why                                      | `exception.reason()`                                      | `error.reason`, one of four strings           | `error.reason`, whose type is `Reason` | `Reason` | `reason`, a `Reason` |
| The reasons                              | `LENGTH`, `CHARACTER`, `PADDING`, `TRAILING`, `DECODER`; on the Java's `main`, not released, the first four, and `DECODER` is removed | the first four                                | the first four, as strings | `ReasonLength`, `ReasonCharacter`, `ReasonPadding`, `ReasonTrailing`, whose text is the suite's | `Length`, `Character`, `Padding`, `Trailing` |
| Where                                    | `exception.index()`, `-1` for a refusal of length         | `error.index`, absent for a refusal of length; on the TypeScript's `main`, not released, a refusal's `syntax` is handed `undefined` for it | `error.index`, `None` for a refusal of length | `Index`, -1 for a refusal of length | `index`, an `Option<usize>` |
| Octets of a number the options refuse    | `BytesConstraintException`, an `IllegalArgumentException` | `BytesConstraintError`, a `RangeError`        | `BytesConstraintError` | `*ConstraintError` | `BytesParserError::Constraint`. On the Rust's `main`, not released, `BytesParserError::Length` |
| Every refusal of a parse | `BytesParserException`, sealed and abstract, an `IllegalArgumentException`: a `BytesSyntaxException` or a `BytesConstraintException`, and no other; a `switch` over it needs no default | `BytesParserError`, the type `BytesSyntaxError \| BytesConstraintError`, and `isBytesParserError(e)`, a guard that stands for catching the base: `instanceof` narrows over the union, and a later minor version may add a kind, so a caller keeps a default arm | `BytesParserError`, a `ValueError`: a `BytesSyntaxError` or a `BytesConstraintError`, and no other | `ParserError`, an interface that `*SyntaxError` and `*ConstraintError` alone implement, the target of `errors.As`; a type switch over it has a `default` | `BytesParserError`, the enum of `Syntax` and `Constraint`, and on the Rust's `main`, not released, of `Syntax` and `Length`, `#[non_exhaustive]`, so a `match` on it has an arm for the rest |
| Which option, and the number of octets counted from the text's size | `exception.constraint()`, `exception.count()`, `exception.bound()`, the figure the text was held to, or -1 where the constraint has none | `error.constraint`, `error.count`; `error.bound?`, a `number`: the figure a length was held to, absent for every other constraint | `error.constraint`, whose type is `Constraint`, `error.count`, and `error.bound`, the figure a length was held to, an `int`, or `None` for every other constraint | `Constraint`, `Count`, and `Bound`, the figure a length was held to, or -1 for every other constraint. On the Go's `main`, not released, `Count` and `Bound` are each an `int64` | `constraint`, a `Constraint`, `count`, and `bound`, the figure a length was held to, an `Option<usize>`, `None` for every other constraint. On the Rust's `main`, not released, `count` and `bound` are each a `u64`, and every constraint is a length's |
| The three options                        | `MIN_LENGTH`, `MAX_LENGTH`, `LENGTH`                      | the same three, as strings                    | the same three, as strings | `ConstraintMinLength`, `ConstraintMaxLength`, `ConstraintLength`, whose text is the field's name: `MinLength` | `MinLength`, `MaxLength`, `Length` |
| A refusal answered without raising       | `BytesRefusal<T>`: `syntax`, `decoder` and `constraint`, each required, `constraint` handed the figure as `bound`; `BytesRefusal.of(syntax, constraint)` takes two functions for the three methods, and its `decoder` is its `syntax` given `DECODER` at index -1; `throwing()` raises as `parse` does. 1.0.0 calls `decoder` where `java.util.Base64` refuses a text. On the Java's `main`, not released, `BytesRefusal` is removed, and a format is built with a `ReadRefusal` and a `WriteRefusal` (A format) | `BytesRefusal`: a `BytesSyntaxRefusal` or a `BytesConstraintRefusal`; the constraint refusal's `bound?` is the same, and an `index?` is absent where a refusal names no place. On the TypeScript's `main`, not released, removed, and a format is made with a `readRefusal` and a `writeRefusal` (A format) | On the Python's `main`, not released, a format is made with a `read_refusal` and a `write_refusal` (A format) | On the Go's `main`, not released, a format is made with a `ReadRefusal` and a `WriteRefusal` (A format) | |

The reason and the index are the same in every port, and the suite holds each port to them. The
Java's `DECODER` is the reason its 1.0.0 gives, with no index, for a long base64 text that
`java.util.Base64` refuses, which the suite does not allow ([`differences.md`](differences.md)). On
the Java's `main`, not released, a read of a text that `java.util.Base64` refuses reads the text a
second time by the library's own scan, where the read calls its refusal, and refuses it with the
reason and the index every other port gives; the `tryRead` forms and `isValid` do not run that read.
`DECODER` and `BytesRefusal` are removed there. A refusal under `allow_missing_padding` is a syntax
refusal, of the four reasons, and the option names no constraint. The message is each port's own,
and holds nothing of the text, as no field or cause of a refusal does (the contract's Judging a
case).

Either refusal is a `BytesParserError`, a `ValueError`, in the Python. In the Go each is a type of
its own, a pointer that `errors.As` finds, and each is a `ParserError`, an interface the two alone
implement. In the Rust the two are the members of one enum, `BytesParserError`. `Encoding`,
`BytesParserError`, `Reason` and `Constraint` are `#[non_exhaustive]` there, so a `match` on one has
an arm for the rest. A later version may add a kind of refusal, as it may a reason, so a caller of
the Python, the Go or the Rust keeps a default arm.

## What is ruled, and what awaits a ruling

Two issues change the surface: ltr8-io/ltr8-bytes#54, the index of a refusal that a port's host's
decoder gives none for, and ltr8-io/ltr8-bytes#55, the option `allow_missing_padding`. The suite
holds the cases of both, and marks each case whose answer rests on a point not ruled
([`../conformance/cases/README.md`](../conformance/cases/README.md), The choices). The Java's `main`
holds both, from ltr8-io/ltr8-bytes-java#23, and neither is released. #54 asks nothing of the other
four ports. The TypeScript's, the Python's, the Go's and the Rust's `main` have the option of #55,
not released, since ltr8-io/ltr8-bytes-typescript#20, ltr8-io/ltr8-bytes-python#14,
ltr8-io/ltr8-bytes-go#13 and ltr8-io/ltr8-bytes-rust#12.

**ltr8-io/ltr8-bytes#54.** The owner, 2026-12-22: "I think the answer is for the library to provide
a path to get the index which would run a potentially slower read over the data. It isn't giving
the index because it doesn't get it." Then, of the two options the issue's comment set out for who
runs that read: "yes.. take the second option for getting the index.. runs only when the caller
asks." So it is ruled that the library provides a path to get the index, by a potentially slower
read over the data, which runs only when the caller asks.

Then, of the Java as ltr8-io/ltr8-bytes-java#23 wrote it, where every `parse` reads the text again
where `java.util.Base64` refuses it, and `tryParse` and `isValid` do not: "I expected an extra
method so that the caller could request where the error occurred possibly giving the exception
reason so the index could be found faster. The parse moving for 10µs to 120–143 µs is what we
wanted to avoid... although as you've said it only happens on refusal so keep it as is. No extra
method required." The 120 to 143 µs in those words was the pull request's first measurement, since
corrected. By the Java's README, Speed, a 64 KiB text refused at its end costs a `parse` about 41 µs
where the JDK's refusal alone took about 10 µs, and a 12 MiB one about 18 ms where it took about
7.5 ms.

So the Java is kept as it is on its `main`, not released: a refused `parse` reads the text a second
time by the library's own scan, where `java.util.Base64` refuses it, and gives the reason and the
index every other port gives. `tryParse` and `isValid` do not run that read, and there is no extra
method.

Of the third point, that the hub withdraws the difference, the owner said nothing in words. The
difference is withdrawn here because no refusal a caller is given lacks its reason and its index:
the entry of `differences.md` and the allowance of the cases' README go, and every port is held to
each case's reason and index. That is this hub's reading of what the rulings leave, and awaits the
owner. No case's answer rests on it, and the `long-texts` family asks it. The Java's reader on its
`main` takes no allowance.

What awaits a ruling, as the issue proposes it:

- Its second point: `DECODER` stays a member of the enum and is no longer given, since removing a
  member breaks a caller's switch. `BytesRefusal.decoder` stays, is no longer called, and its
  documentation says so. Recommended. The Java's `main` did so from ltr8-io/ltr8-bytes-java#23,
  and removes both since ltr8-io/ltr8-bytes-java#24, which puts a format in place of the parser
  and breaks a caller's code in any case, in the next minor release.
- Its fourth point, the version: the Java's change alone could be a patch of the Java; withdrawing
  the allowance changes what the suite holds every port to, and the hub says whether that is a
  minor version. Recommended: released with the option of #55, if that is ruled, as a minor version
  in every port together.

**ltr8-io/ltr8-bytes#55.** The owner, 2026-12-22: "So its also a question of providing lenient
options to parsers." And of the family's options: "I accept the allow_ vs refuse_ naming. I also
agree they become syntax refusals." The option itself is not ruled. What awaits a ruling, as the
issue proposes it, each recommended but the last:

1. `allow_missing_padding`, an option of the parser of base64 and base64url, off unless set. Under
   it the last quantum's padding may be absent, or short of what completes it: `TQ` and `TQ=` read
   as `TQ==` does, `TWE` as `TWE=`. Off, every text is read as today.
2. What stays refused under it: a last quantum of one character, which holds no octet, with or
   without `=`; more `=` than complete the quantum; a `=` that begins a quantum or follows its first
   character, and a character after the padding, as today; the alphabets, as today; bits beyond the
   last octet read, as `choice-trailing-bits` has them today.
3. The reasons: none is added. Off, `TWE` is refused for `LENGTH`, with no index, as today. On,
   `LENGTH` refuses a text whose last quantum is one character with no `=`, and `PADDING` and
   `TRAILING` keep their places. The family's rule asks of such an option a syntax refusal with "a
   reason and an index"; `LENGTH` names no position in any port, by this hub's design, and keeps its
   absent index. That absent index awaits a ruling of its own.
4. The order of judgement: the length is judged first today, as a whole number of quanta; under the
   option it is judged as a length of 4n, 4n + 2 or 4n + 3 characters before the padding, and the
   padding after it. **The point's words and its table conflict.** Read as judging first the
   length of the characters before the padding, the words refuse `TWFuT=` for `LENGTH`, where the
   table refuses it for `PADDING` at 5. Read as judging the whole length first, as RFC 7515
   appendix C does, they refuse `TQ===` and `TWE==` for `LENGTH`, where the table refuses each for
   `TRAILING` at 4. The suite follows the table, which contradicts the words at `TWFuT=`: a text of
   4n + 1 characters is refused for its length where it does not end in `=`, and is otherwise read
   on. That awaits a ruling. The README's row for this point names every case whose answer differs
   under either of those readings, or with the length judged after the scan from the left.
5. `length`, `min_length` and `max_length` count the octets the text decodes to, from its size, as
   today; `count` answers under the parser's option. What is undecided, and awaits a ruling, is
   where that `count` lives. Today `count` is the encoding's, `BytesEncoding.count(text, from, to)`
   in the Java, and no parser has one. So either the encoding's stays strict and the parser gains a
   `count` that answers under its option, or the encoding's is the one, and answers as today. No
   case asks `count`. The Java's `main` does the first, not released: the encoding's `count` stays
   strict, and `BytesFormat.count(text, from, to)`, of octets too, counts a text short of its
   padding as its padded quantum, `TQ` and `TQ=` as `TQ==`. The Go's `main`, not released, has a
   format's `Count`, `CountRange` and `CountBytes`, which count under its `AllowMissingPadding`,
   and no `count` of the encoding. The TypeScript's, the Python's and the Rust's `main` have no
   `count`. A write under the option pads as without it, in every port's `main` and by the suite.
6. Base32: not recommended now, since RFC 9651 and RFC 7515 need base64 and base64url alone.

The issue says nothing of a parser of base32 or base16 given the option, and the TypeScript's
options object and the Go's `Options` are one type for the four encodings, so the ports could
part on it. The hub has no option that applies to one encoding and not another, so it follows its
rule for options that admit nothing: **a parser of base32 or base16 is not made with the option
set**, and the case is `{"options": true}`; with it `false`, one is made as without it, since a host
whose options are one type cannot tell `false` from unset. That is this hub's choice, and awaits a
ruling; the README's last row of The choices names its cases. The Java's `main` does the same: its
`BytesFormat.Builder.build()` throws `IllegalArgumentException` where `allowMissingPadding` is set
for base32 or base16, and builds the format where it is false. So does the TypeScript's `main`:
`bytesFormat` throws a `RangeError` where `allowMissingPadding` is set for base32 or base16, and
makes the format where it is false. So does the Python's `main`: `BytesFormat` raises `ValueError`
where `allow_missing_padding` is set for base32 or base16, and makes the format where it is `False`.
So does the Go's `main`: `NewFormat` answers an `error` where `AllowMissingPadding` is set for
base32 or base16, and makes the format where it is false. So does the Rust's `main`:
`BytesFormatBuilder::build()` answers a `BuildError` where `allow_missing_padding` is set for
base32 or base16, and builds the format where it is false.

A new option is a minor version, released in every port together, by the family's rule. No version
is set for either issue.

## What the host answers

Each port takes its language's bytes and text, and defines a type for neither. Each host's decoder
was asked the 2,572 texts of the suite at this hub's commit 636edf1 that have no options and no lone
surrogate, and then every text of up to 8 characters, or 10 in Go, made of two of the alphabet's, a
line feed, and `=` or a space. Python was run at 3.11 to 3.15, and Go at 1.27.5. The suite has grown
since, and the run was not repeated.

| Question | Python | Go | Rust |
| --- | --- | --- | --- |
| Reading base64 | `binascii.a2b_base64(text, strict_mode=True)` is right at 3.12.16 and in the newer lines. At 3.11.18 it takes padding that follows a whole quantum, `TWFu====`, so the port refuses a text that ends in three `=` first, at every version | `base64.StdEncoding` skips a line feed and a carriage return anywhere, and is right for a text that has neither | none |
| Reading base64url | no: `urlsafe_b64decode` skips what it does not know, and takes `+` and `/` | `base64.URLEncoding`, as base64 | none |
| Reading base32 | `base64.b32decode` is right | `base32.StdEncoding` skips the same two, and takes a `=` too few, `AAAAAAA=A`; it is right for a text of whole quanta that has neither | none |
| Reading base16 | `binascii.unhexlify` is right; `bytes.fromhex` skips spaces | `hex.DecodeString` is right | none |
| Writing each | right, with `bytes.hex` for base16 | right | none |
| Why and where it refuses | no | no: `CorruptInputError` has another index in 21 of 499 refusals, and no reason | none |

**A port that reads by its host's decoder refuses by its own scan**, as the Python does. It judges
the size and the options, hands the text over, and where the host refuses, it scans the text for the
reason and the index. So it gives the suite's answer for every text, and takes no allowance for a
host's decoder: none of the three has a `DECODER`. The Java's `main`, not released, scans the same
way where `java.util.Base64` refuses a text, in a read that calls its refusal
(ltr8-io/ltr8-bytes#54).

- The Python reads base64, base64url and base16 by `binascii`, and base32 by `int`, with a check of
  its own where the host takes more than the encoding has. It writes by the host.
- The Go reads each by its own scan, and writes by the host's encoders.
- The Rust reads and writes each by itself.

**The `host-decoders` family holds what the hosts' decoders take.** Four line feeds in a text of
base64, or eight in one of base32, leave its length whole, and Go's decoder skips them. A port that
handed its texts to it and looked no further fails those cases.

## Beside the names

**The Python.**

- It is imported as `ltr8.bytes`, and no example binds the name `bytes`, which is the language's.
- A text is a `str`, and an index counts code points. In 1.0.0 no read takes `bytes`, which is a
  `TypeError`, and the port declares that it lacks `octets`. On its `main`, not released, a read
  takes octets too, `bytes`, a `bytearray` or a C-contiguous `memoryview` of bytes, read in place,
  its index counting octets, and the port declares nothing. It asks the cases of a lone surrogate,
  since a `str` holds one.
- `pos` and `endpos` are passed by place or by name. A negative one is 0 and one past the text is
  its end, as `re` has it, so neither is out of range, however large. A part is held to the options
  alone, and nothing that stands around it is counted.
- The empty text is read as `b""`, which is false, so the answer of a read whose name begins `try_`
  is tested with `is None`.
- `is_valid_bytes` and `parser.is_valid` read the text and drop the octets, so each costs what a
  read does. On its `main`, not released, `is_valid` and the reads whose name begins `try_` judge
  the text first, and hand the host's decoder only a text of the form, so that they make no
  exception.
- The size of a text is its code points, `len(text)`, a lone surrogate one, and on its `main`, not
  released, of octets the characters UTF-8 decodes them to, each maximal subpart one.
- An option is unset where it is `None`, and a 0 is set. A `bool` is no number here: it is a
  `TypeError`, as a wrong type of text or of encoding is, also from a read that answers `None` or a
  boolean. An encoding that is a `str` and none of the four is a `ValueError`. On its `main`, not
  released, `allow_missing_padding` is a `bool`, `False` where it is not given, and any other value,
  `None` among them, is a `TypeError`.
- `bytes_text` and `parser.violation` take `bytes`, `bytearray` and `memoryview`. On its `main`,
  not released, so do `write`, `write_value`, `is_writable` and `is_writable_value`, a `memoryview`
  of any layout, each read through the buffer of the built-in type.
- Two parsers of the same encoding and the same options are equal. One given a `max_length` of 16
  MiB admits what one with none admits, and is not equal to it. On its `main`, not released, two
  formats are equal where their encoding, their options and their refusals are, and the same holds
  of one given a `max_length` of 16 MiB.
- **A format's own type takes the bare names**, on its `main`, not released: `read`, `try_read`,
  `write` and `is_writable` are of the octets, and a second type keeps a name for it: `read_str`,
  `read_value`, `write_str`, `write_value`.
- **A type is told by the object's own type**, on its `main`, not released, and never by
  `isinstance`, which asks an object's `__class__`: a text, octets, the encoding,
  `allow_missing_padding`, a figure, and the other side of `==`.
- **A value of the host's is read and written by what it holds**, on its `main`, not released: no
  method of a subclass of `str`, `bytes` or `bytearray` is run, but the release of its buffer, which
  the host calls from Python 3.12.

**The Go.**

- A text is a `string`, which holds any bytes, and an index counts bytes. One read serves a text and
  its octets. On its `main`, not released, a format reads a range of a `[]byte` too, judged where it
  is, and an index of a range counts from the start of the text given. The port declares that it
  lacks `lone_surrogates`.
- An option is a `*int`, unset where it is `nil`, since 0 is a number that a caller sets. Go 1.26
  writes one as `new(32)`. On its `main`, not released, it is an `*int64`, written as
  `new(int64(32))`.
- A refused text gives a `nil` slice and an `error`. The empty text gives an empty slice that is not
  `nil`.
- **In 1.0.0 the zero value of `Encoding` is no encoding, and a read or a write with it panics**,
  and `NewParser` refuses it. On its `main`, not released, the zero `Encoding` is the option not set
  in `Options`, and `NewFormat` makes base64's format of it. The zero `Format` is none that a caller
  made, and each of its methods panics. `NewFormat` refuses an `Encoding` that is none of the four
  with an `error`, beside a nil `*Format`.
- Two parsers cannot be compared with `==`, which does not compile. On its `main`, not released,
  neither can two `Format`s; two `*Format` are equal where they are the same format.
- The package is `octets`, in the module `ltr8.io/bytes`: `octets.Base64.Parse(text)`, and on its
  `main`, not released, `octets.Standard.Parse(text)`. Its caller often imports the standard
  library's `bytes` too, and of two packages named `bytes` one has to be renamed at each import.

**The Rust.**

- A text is anything that gives its bytes, a `str` or bytes that may be no UTF-8, and an index
  counts bytes. One read serves both. The port declares that it lacks `lone_surrogates`.
- The standard library has no base encoding, and the exception for a crate is for a value and not
  for a decoder. So the port reads and writes each by itself.
- An option is a `usize`, and on its `main`, not released, a `u64`, unset where the builder is not
  given it. A setter called twice keeps the second. It cannot be given the 12 the suite states below
  zero; the contract's section The options says what the reader does with them.
- The builder, its setters and `build` are `const`, so a parser with options can be a `static`. Two
  parsers are equal as in the Python. On its `main`, not released, a format with options can be a
  `static` too, and two formats are equal where their encoding and the options in force are: one
  given a `max_length` of 16 MiB is equal to one given none.
- `Encoding::ALL` is a slice and no array. An array's length is in its type, so a fifth encoding
  would break the callers who name that type.
- The names are imported from `ltr8_bytes`, of the crate `ltr8-bytes`, which needs `alloc` and not
  the standard library, and whose one dependency is ltr8-unicode-units, which counts the code
  points of a text and declares `alloc` itself.
