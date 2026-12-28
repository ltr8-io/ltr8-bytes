# ltr8-bytes

ltr8-bytes reads and writes the base encodings of
[RFC 4648](https://www.rfc-editor.org/rfc/rfc4648), base64, base64url, base32 and base16, in which
octets are carried as text where only text can go.

Each encoding writes a sequence of octets, of any length, as characters of a small alphabet of
ASCII letters, digits and signs, and reads that text back to the same octets. The value is the
octets; the text is how they travel.

ltr8-bytes is one library for the base encodings in several languages, and every port answers
alike. This repository is the project's hub, and holds what the ports share and none of them owns:
the issues, the conformance suite and the versions, for every language. The documentation of the
ltr8 libraries is published at https://ltr8.io.

A text of more octets than the limit is refused before it is read. The limit is 16 MiB by default, a
caller raises it to 128 MiB at most, and beside an exact length it is 128 MiB:
[`docs/surface.md`](docs/surface.md) names the options. The limits are the library's and no
standard's, and count the octets and not the text. More than that takes a decoder of one's own. A
write is held to the same limit, so a format writes no text its own read refuses: the Java's, the
TypeScript's and the Python's `main` do so, not released, and the Go's and the Rust's writes are not
limited until their formats come.

Every port has released 1.0.0: the Java, the TypeScript, the Python, the Go and the Rust, each in
its own repository. [`docs/surface.md`](docs/surface.md) gives each question and its name in each
language.

## The ports

| Port       | Repository                                                                | Package                            | Released | Minimum runtime               |
| ---------- | ------------------------------------------------------------------------- | ---------------------------------- | -------- | ----------------------------- |
| Java | [ltr8-bytes-java](https://github.com/ltr8-io/ltr8-bytes-java) | [`io.ltr8:ltr8-bytes`](https://central.sonatype.com/artifact/io.ltr8/ltr8-bytes) | 1.0.0 | Java 21 |
| TypeScript | [ltr8-bytes-typescript](https://github.com/ltr8-io/ltr8-bytes-typescript) | [`@ltr8/bytes`](https://www.npmjs.com/package/@ltr8/bytes) | 1.0.0 | Node 24, or a current browser |
| Python | [ltr8-bytes-python](https://github.com/ltr8-io/ltr8-bytes-python) | [`ltr8-bytes`](https://pypi.org/project/ltr8-bytes/) | 1.0.0 | Python 3.11 |
| Go | [ltr8-bytes-go](https://github.com/ltr8-io/ltr8-bytes-go) | [`ltr8.io/bytes`](https://pkg.go.dev/ltr8.io/bytes) | 1.0.0 | Go 1.26 |
| Rust | [ltr8-bytes-rust](https://github.com/ltr8-io/ltr8-bytes-rust) | [`ltr8-bytes`](https://crates.io/crates/ltr8-bytes) | 1.0.0 | Rust 1.85 |

This table is the record of what is released, and is changed with each release. Each port's
README says how to install and use it.

## Versions

The ports agree on `MAJOR.MINOR`, and the patch is each port's own. Every port at `1.0.x` has the
same surface and gives the answers of the conformance suite at `1.0`, but for the differences
[`docs/differences.md`](docs/differences.md) lists, and a conformance run that passed between the
commits released. A minor or major version is released in every port together, and a port with
nothing to change still releases the number. A patch is one port's, and moves no other port's
number. A prerelease is a port's own, spelled as its ecosystem spells one, and claims no alignment
with the other ports. A new port joins at the current `MAJOR.MINOR`, at a patch of its own, normally
`.0` and higher where its registry already holds that number, once it passes the suite. The
conformance suite at project version `MAJOR.MINOR` is this repository at the tag `vMAJOR.MINOR.0`.
The table below records what each port has released.

The first project version is 1.0.0, and every port has released it. This repository is tagged
`v1.0.0` at `8c1d332`.

## Conformance

The conformance suite is kept here, under [`conformance/`](conformance/README.md). It is what "the
ports agree" means. Its stated cases are written, in
[`conformance/cases/`](conformance/cases/README.md); the comparison of ports is not written yet.

## No port is the reference

RFC 4648 is. A port is right where it answers as the RFC says, and two ports that disagree are
settled by reading the RFC, never by which was written first or which is published. The suite
finds the disagreement; it does not say who is wrong.

## Reporting a problem

A report about any port, or about the project, is filed at
[ltr8-io/ltr8-bytes/issues](https://github.com/ltr8-io/ltr8-bytes/issues). The ports' own
repositories take no issues.

A useful report of a wrong answer holds the value, the question asked of it, what RFC 4648 says
should happen, what each port you tried did, and the version of each with the runtime it ran on. A
value on which two ports disagree is a report even when you cannot tell which one is wrong. A
place where the documentation is wrong, or a proposal, is filed the same way.

## Contributing

The ports must answer alike, so a change is made by the project across every port at once, from an
issue here. Pull requests from third parties are not accepted, in this repository or in any port:
you contribute by filing an issue. [CONTRIBUTING.md](CONTRIBUTING.md) says what to file and what
happens to it.

## Licence

Copyright (c) 2026, [Litterat Pty Ltd](https://litterat.io).

Apache License 2.0; see [LICENSE](LICENSE).
