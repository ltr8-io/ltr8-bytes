# Where the ports differ on purpose

A difference between two ports is a defect in one of them unless it is listed here. An entry says
what differs, why, and whether it changes an answer: one that does has a rule in the conformance
suite, named in the entry, so that the suite expects it and nothing else.

Two are listed, and one changes an answer.

## Ones that change an answer

- **The Java port refuses a long base64 text as its host's decoder does.** For speed, it hands a
  base64 or base64url text of 24 characters or more that its options admit and whose length is
  right, held in a `String`, a `StringBuilder` or an array of octets, to `java.util.Base64`, and
  refuses a text that decoder refuses with the reason `DECODER`, which names no position, in place
  of the reason and the index a case states. In an array of octets it is a text of 64 octets or more
  as well, whose octets are a whole number of quanta as its characters are. Of the cases of octets,
  those are `no-utf8.base64.long.5` and `.7`, and the same two of base64url. The verdict is the
  case's, and every entry point that scans the text itself, a `CharBuffer`'s among them, gives the
  case's reason and index. The rule is the suite's allowance for a host's decoder, in
  [`conformance/cases/README.md`](../conformance/cases/README.md), The reasons.

## Ones that change no answer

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
