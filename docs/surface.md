# The questions, and what each port calls them

A port is the same questions in its language's idiom. This is the map: a question in the first
column is asked of every port that has it, under the name its row gives, and an empty cell says
the port has no such entry point. A name a port adds or changes is added or changed here in the
same change. Before a port's first version its names are free; after it, a rename is a major
version.

The entry points are those the case format names, so that a port's reader asks each case through
every one its port has.

## The encodings

| Question                         | Java                                      | TypeScript                           |
| -------------------------------- | ----------------------------------------- | ------------------------------------ |
| One of RFC 4648's four encodings | `BytesEncoding`, an enum                  | `BytesEncoding`, one of four strings |
| The four                         | `BASE64`, `BASE64URL`, `BASE32`, `BASE16` | the same four, as strings            |
| All of them, in the RFC's order  | `BytesEncoding.values()`                  | `BYTES_ENCODINGS`, a frozen array    |
| Octets                           | `byte[]`                                  | `Uint8Array`, the host's             |

## Reading and writing

| Question                                               | Java                                                         | TypeScript                                    |
| ------------------------------------------------------ | ------------------------------------------------------------ | --------------------------------------------- |
| The octets of a text, raising a refusal                | `encoding.parse(text)`                                       | `parseBytes(text, encoding)`                  |
| The octets of a text, or nothing where it is refused   | `encoding.tryParse(text)` → `Optional<byte[]>`               | `tryParseBytes(text, encoding)` → `undefined` |
| Whether a text is of the encoding                      | `encoding.isValid(text)`                                     | `isValidBytes(text, encoding)`                |
| The same three of a text given as its octets           | `parse`, `tryParse`, `isValid` of `(byte[] text, from, to)`  |                                               |
| The same three of a range of a larger text             | `parse`, `tryParse`, `isValid` of `(text, from, to)`         |                                               |
| Why and where a text is refused, without raising       | `parse(text, from, to, destination, offset, BytesRefusal)`   |                                               |
| The text of octets, padded                             | `encoding.text(octets)`, and `text(octets, from, to)`        | `bytesText(octets, encoding)`                 |

## A parser with lengths

| Question                                       | Java                                                            | TypeScript                                                |
| ---------------------------------------------- | --------------------------------------------------------------- | --------------------------------------------------------- |
| A parser made from options                     | `encoding.parser().length(n).minLength(n).maxLength(n).build()` | `bytesParser(encoding, { length, minLength, maxLength })` |
| The parser of an encoding with no option       | `BytesParser.BASE64` and three more                             | `bytesParser(encoding)`                                   |
| Its reads                                      | `parse`, `tryParse`, `isValid`, each of the forms above         | `parse`, `tryParse`, `isValid`                            |
| The option octets break, if any                | `parser.violation(octets)` → `Optional<Constraint>`             | `parser.violation(octets)` → a string or `undefined`      |
| What it was made of                            | `encoding()`, `length()`, `minLength()`, `maxLength()`          | `parser.encoding`, `parser.options`, frozen               |
| Options that admit nothing make no parser      | `IllegalArgumentException` from `build()`                       | `RangeError` from `bytesParser`, of the first reason      |
| Why options admit nothing                      | the message of that exception                                   | `bytesOptionViolations(options)` → every reason, in order |

## A refusal

| Question                                 | Java                                                      | TypeScript                                    |
| ---------------------------------------- | --------------------------------------------------------- | --------------------------------------------- |
| Text that is not of the encoding         | `BytesSyntaxException`, an `IllegalArgumentException`     | `BytesSyntaxError`, a `SyntaxError`           |
| Why                                      | `exception.reason()`                                      | `error.reason`, one of four strings           |
| The reasons                              | `LENGTH`, `CHARACTER`, `PADDING`, `TRAILING`, `DECODER`   | the first four                                |
| Where                                    | `exception.index()`, `-1` for a refusal of length         | `error.index`, absent for a refusal of length |
| Octets of a number the options refuse    | `BytesConstraintException`, an `IllegalArgumentException` | `BytesConstraintError`, a `RangeError`        |
| Which option, and the number of octets   | `exception.constraint()`, `exception.count()`             | `error.constraint`, `error.count`             |
| The three options                        | `MIN_LENGTH`, `MAX_LENGTH`, `LENGTH`                      | the same three, as strings                    |

The reason and the index are the same in every port, but for `DECODER`, the Java's difference
[`differences.md`](differences.md) lists. The message, the text quoted and the cause are each
port's own.
