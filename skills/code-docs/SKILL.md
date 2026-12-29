---
name: code-docs
description: Write or review the documentation that lives with code - module, class, and function docstrings, constants, comments on non-obvious rules, test names, error messages, subsystem overviews, and tutorials with runnable examples. Use when adding a module or subsystem, documenting a new API or invariant, writing a tutorial, reviewing whether a change explains why its code exists, or keeping docs timeless, without history words such as moved from, now, or no longer. For other documents, use clear-explanations.
license: Apache-2.0
metadata:
  author: Mihailo Milenković
  version: "1.0"
---

# Code docs

Write docs that a reader, a person or an AI agent, can act on without reading the code first.

**Bad:**

```python
"""WAL helpers."""
```

**Good:**

```python
"""Write-ahead log segments: how the store appends records and replays them after a crash.

Why a log
---------
A page write can tear: a crash can leave half of an 8 KiB page on disk. The store therefore appends each
change to the log, and syncs the log before it changes a page. After a crash, replay applies every record after
the last checkpoint.

`commit` returns after `Segment.sync` flushes the record's segment, so the log holds every committed change. A
crash during an append can leave a partial record at the end of the last segment. `Record.verify` finds it by
its checksum, and replay stops there. A bad checksum on any earlier record means that the log is damaged, and
`read_records` raises `CorruptRecord`.

Layout of one 64 MiB segment
----------------------------
    offset 0     header     magic, segment number, first sequence number (24 bytes)
    offset 24    records    length (4) | checksum (4) | sequence (8) | payload, back to back
    end          zeros      unused space, which replay reads as the end of the segment

For example, a payload of 100 bytes takes 116 bytes with its frame. As the first record, it fills offsets 24 to 139.
"""
```

The bad one leaves three questions open: why the log exists, which changes survive a crash, and what replay does
with a partial record.

`$clear-explanations` has the principles for every text. This skill adds what is special about text that lives with
code. For a tutorial or an overview of a subsystem, read both. For docstrings and comments, this one is enough.

# What to write, and what to leave out

- **Write what the code can't say:** the reason, the limits, the units, who calls it, and what breaks without it.
- **Leave out what the name and the types already say.** A small function with a clear name needs one line, or
  nothing if the project allows that.
- **Say only what you know.** Find the reason in the code, its tests, its history or its design note. If it isn't
  there, ask, or write that it's unknown. Never guess: readers take a comment as fact.
- **Follow the project's conventions** for format, names, and which code needs a docstring. Document what you add or
  change properly, even if the code around it has poor docs.

**Bad:**

```python
def delivery_days(order: Order) -> int:
    """Get the delivery days.

    Args:
        order: The order.

    Returns:
        The delivery days.
    """
```

**Good:**

```python
def delivery_days(order: Order) -> int:
    """Count the working days from payment to delivery. The day of the payment counts as day 0."""
```

# Modules and subsystems

1. **Purpose and scope, in one line:** what the module does, and who calls it.
2. **Why before how:** the problem that the code exists to handle. One sentence of why explains every rule after it.
3. **One worked example with real sizes, types and counts.** Use the same example in the design note, the docstrings
   and the tests.
4. **The data that the code works on:** a table of fields or shapes, a byte layout, or the generated SQL. Keep it short
   enough to check by eye.
5. **Each rule with the name of the code that enforces it:** "a write that times out fails to the caller
   (`retry_policy`)". Then a reviewer can check that both agree.
6. **One word for each concept,** also across code, tests and error messages.
7. **What a thing is, before what it isn't:** "the log holds every committed change until the next checkpoint", and not
   "the log is not a cache". Keep a negative that states a real limit, such as "a page write is not atomic".

# Classes, functions and smaller parts

| Part | Say |
| --- | --- |
| Class | what it represents, its owner and lifetime, and its invariants, with the method that maintains each one |
| Function | the result, in domain terms; then the units, valid ranges, errors and side effects that aren't obvious |
| Constant | what the value means, and where it comes from |
| Comment | the reason for a step, at the step |
| Test | the behaviour, in its name; add a comment only if the name doesn't show which defect it catches |
| Error message | what failed, the actual values, and what to change |

```python
class Segment:
    """One 64 MiB log file: a header, the records, and zeros in the unused space.

    The writer thread owns a segment while it is the last one in the log; after that it is read-only. `tail` is the
    offset of the first free byte, and only `append` moves it.
    """


def append(segment: Segment, payload: bytes) -> int:
    """Append one record to `segment` and return its sequence number.

    The record can still be lost in a crash until the next `Segment.sync`; `commit` calls the sync. Raises
    `SegmentFull` when the record and its 16-byte frame don't fit after `segment.tail`.
    """
```

## Arguments, results and errors

Follow the project's format, such as `Args:`, `Returns:` and `Raises:`. If it has none, use sections for two or more
entries, as below, and a sentence for one, as in `append`.

- **Argument:** only what the type can't say, such as the unit, the range, or what `None` means.
- **Result:** only what the first line leaves out, such as what comes back when nothing is found.
- **Error:** only one that the caller can handle, and when it happens.

```python
def read_records(segment: Segment, start: int, limit: int) -> list[Record]:
    """Return the records of `segment` from `start` on, in the order of their sequence numbers.

    Args:
        start: Sequence number of the first record, not its offset in the file.
        limit: Largest number of records to return, from 1 to 1,000.

    Returns:
        An empty list if the segment ends before `start`. A partial record at the end is left out.

    Raises:
        CorruptRecord: A record before the last one doesn't match its checksum.
    """
```

## Constants, comments, tests and errors

**Bad:**

```python
RECORDS_OFFSET = 24  # the records offset

offset += 16 + length  # add 16 and the length


def test_replay_2(): ...


raise SegmentFull("record too large")
```

**Good:**

```python
# After the segment header: magic (8 bytes), segment number (8), first sequence number (8).
RECORDS_OFFSET = 24

offset += 16 + length  # The length counts only the payload, without the 16-byte frame.


def test_replay_stops_at_a_partial_record(): ...


raise SegmentFull(
    f"record needs {needed} bytes, but segment {n} has {free} left: start a new segment"
)
```

# Docs that stay true

A docstring or a comment describes the current code, for a reader who has never seen the pull request. The history
belongs in the commit and the pull request.

- When you change code, rewrite its docs as if it had always worked that way.
- Leave out comparisons with an older version ("previously", "no longer", "now uses"), and details that go out of
  date: pull request and ticket numbers, plan phases, branch names, and "for now".
- If something is temporary, say who needs it and when it can be deleted: "delete when every reader
  parses version 2 segments".

**Bad:** `# Now uses the checksum instead of the length, see #212.`

**Good:** `# Check the checksum, not the length: a partial record can still have a valid length.`

# Put examples where people look

- Put the example in the docstring, or in a tutorial whose path is in the module's docstring.
- Name a script after what it shows, such as `examples/wal_replay.py`.
- Use the same numbers in the docstring and in the tests. Then the tests check the docs, and one search finds both.
- Run the code of a tutorial in a test. Code that nothing runs goes out of date.
- If AI agents have to use an API, add one line to the nearest `AGENTS.md` that leads to its tutorial.

# Before you finish

For a new module or a new public API, test the docs on a reader who can't see how the code works:

1. Copy the signatures and docstrings that you added or changed, without the function bodies. `go doc -all ./wal` and
   `python -m pydoc store.wal` print them for a whole package or module.
2. Paste them into the prompt of a subagent, and tell it not to open the repository.
3. Ask it: "What is this for? How do you call it, and what can go wrong? What did you have to guess?"
4. Fix each place where it guessed or got it wrong.

If you can't start a subagent, answer the questions yourself from the same text. Skip this for a small change. An
inline comment needs the code next to it, so check it with the list below.

Then check the docs against the code:

- [ ] Each name, number, unit and error in the docs is in the code.
- [ ] Each reason has a source: the code, a test, the history or the design note.
- [ ] No line only repeats a name or a type.
- [ ] Each error message says what to change.
- [ ] There is no history of the change.
