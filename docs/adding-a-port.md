# Adding a port

A port is the library in another language: the same questions, answered in that language's idiom.

A new port is written from this repository: the contract,
[`conformance/cases/README.md`](../conformance/cases/README.md), the cases beside it,
[`surface.md`](surface.md) and [`differences.md`](differences.md). No port is the reference, and no
answer is taken from another port's code. A question that these do not answer is an issue here, and
is answered here for every port.

## Before any code

1. **An issue here, labelled `new port`.**
2. **What does the platform give?** List what the language's standard library already does with
   octets and with the base encodings. Its type for a sequence of octets is the port's value, and
   the port defines no new one; an immutable type is preferred. Where the platform has none, the
   port defines its own. List also where the platform's own decoders read text that RFC 4648
   refuses, or say another place: the port answers those questions itself. What
   [`surface.md`](surface.md) says of Python, Go and Rust was run, and is to be run again at the
   versions the port admits. It is the port's first design decision and goes in its `CLAUDE.md`.
3. **How it refuses.** A read refuses with a typed error that carries a stable reason, and an index
   but for a refusal of length, or the option broken and the number of octets counted. A language
   that raises has a typed exception, and one that does not returns the error: a `Result` in Rust,
   an `error` in Go. The reason, the index and the option are the contract between ports; the
   message is the port's own. Beside that read a port may have one that answers nothing where it
   refuses, and one that answers a boolean. The empty text is no refusal: it is no octets.
4. **What a text is**, and what an index counts: characters, code units or octets. The length that a
   reason of `LENGTH` judges counts code points in every port, and so does the size an option's
   number is worked out from. The units of a text and its code points are the same for an accepted
   text, and a refused one may part them.
5. **The names**, in the language's idiom, as a column of [`surface.md`](surface.md). The
   questions are fixed; a method, a function, a builder or a record is the language's choice. A port
   need not have an entry point for every row, and an empty cell says that it has none. A column
   marked as a proposal is a start and not a ruling: the port changes it here where the language
   asks for another name.
6. **What it will not have**, and why, as entries of [`differences.md`](differences.md).

## The repository

`ltr8-io/ltr8-bytes-<language>`, its directory beside the others, with:

- a `CLAUDE.md` of its own: its build, the checks before a pull request, its conventions, its
  invariants each with the test that holds it, and its release steps. It says the port is managed
  from here. A worker on the port reads that and not this repository's.
- runtime dependencies of the ltr8 family alone: another ltr8 library, and nothing outside it.
- a `README.md` with the siblings' sections, Issues and contributions and the Licence's copyright
  line among them, and a `CONTRIBUTING.md` that points here.
- the `LICENSE` every ltr8 repository carries, and a `NOTICE`.
- a `CHANGELOG.md`, of what each version changed for its users. It names no version until the owner
  has agreed one.
- CI on the oldest runtime the package admits and on the newest released line.

The repository is created with the siblings' settings, on the owner's word: public, Apache-2.0,
issues off, the creation of pull requests restricted to collaborators, and `main` protected so
that it takes only a pull request whose checks passed. Its package's issues URL is this
repository's.

## Joining the suite

The port has a test that reads every case of [`conformance/cases/`](../conformance/cases/) and asks
it of the library, its reader. [`conformance/cases/README.md`](../conformance/cases/README.md) is
all that its author needs.

- It reads the suite at a commit of this repository, pinned by its full SHA in the port. A script of
  the port fetches it, in CI as on a desk. A suite that was not fetched fails the test.
- It reads the version of the case format that the README's line states, 3, and refuses a suite of
  another version.
- It skips no case but those of a capability the port declares it lacks. The declaration is a row of
  [`differences.md`](differences.md), Capability declarations. `write_options` skips the `value`
  cases that hold any option, since no option of this library is a writer's. `write_reasons` and
  `count` skip nothing: a port that declares `write_reasons` holds every refused write to the
  verdict alone, comparing no constraint, and one that declares `count` compares no count.
- It asks every write a case states, through each write of the parser made with the case's options,
  a write of octets, by parts and into an array where the port has them, and the check of a write,
  and holds each refused write to its constraint and its count, the octets given. It asks the
  writes the contract's rules ask of other cases: the write of a text of every `input`, refused as
  its read is, and the write again of a value read and refused for an option of length, refused for
  the same option with the same count. No case is a spelling out of bounds.
- It holds every refusal for an option of length to the case's `count`, in octets: of a read, the
  octets its text's size holds, counted in code points, or in the characters UTF-8 decodes octets
  to; of a write, the octets given.
- It holds each read that refuses with a reason and an index to the case's, a port that hands a
  text to its host's decoder among them: where the decoder refuses, the port reads the text again
  by its own scan for the reason and the index.
- A wrong answer planted in a copy of the cases is shown to fail it, and so are a wrong count and a
  wrong text written. `ltr8cases.py plant --kind answer` and `plant --kind write` make the copies,
  and the README's section The tools has the commands.
- Its own tests prove each comparison it makes, by a planted wrong answer of each kind in place of
  the port's, which it fails: the verdict, the reason, the index, the constraint, the kind of the
  refusal, the count, the bound where the port's refusal carries one, the value read, the text
  written, the check of a write, and a refused write that appends to its sink (the README, A
  reader's own tests). A comparison that no planted answer fails compares nothing.
- The library's own refusal for a length carries its count beside its bound (`surface.md`). A port
  whose refusal does not carry it yet declares `count`, and its reader compares no count.
- The port's own tests hold what no case states:
  - the texts and the octets at and past a maximum that
    [`conformance/cases/README.md`](../conformance/cases/README.md), The options, lists, each read
    and written, and each refusal held to its bound and its count: with no option, 16,777,216 octets
    and one more; with a `max_length` of 134,217,728, that many and one more; and with a `length`
    below 134,217,728 and no `max_length`, 134,217,728 octets, refused for `length` with the
    `length` as its bound, and 134,217,729, refused for `max_length` with 134,217,728 as its bound;
  - a write into an array without room, where the port has one, which the port refuses as its
    language refuses a wrong argument, and not as a refusal of the library;
  - every text of a few characters over a small alphabet, held to the grammar of The formats, where
    the port reads by its host's decoder;
  - an option that is no whole number, where the language lets a caller write it;
  - a read of a range of a larger text, where the port has one: what stands before and after the
    range changes no answer, and an index counts from the start that `surface.md` says.

A port is one of the ports when its reader passes every case it is asked, and every difference is
an entry of `differences.md`. The comparison of ports that
[`conformance/README.md`](../conformance/README.md) describes is not written, and a new port writes
no adapter for it.

## Joining the project

1. Its column in [`surface.md`](surface.md), as the port is and with no mark as a proposal; its row
   in `README.md`'s table and in each of `CLAUDE.md` and [`releasing.md`](releasing.md); and its
   option in the issue form.
2. A release candidate through a trusted publisher where the registry has one, with no token stored
   anywhere, approved by the owner. A Go module has no candidate: its tag is as public and as
   lasting as a release's.
3. The release that aligns it, on the owner's word: a patch of its own of the current `MAJOR.MINOR`,
   normally `.0` ([`releasing.md`](releasing.md)).
