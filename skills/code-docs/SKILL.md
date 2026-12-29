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
its checksum, and replay stops there.

Layout of one 64 MiB segment
----------------------------
    offset 0     header     magic, segment number, first sequence number (24 bytes)
    offset 24    records    length (4) | checksum (4) | sequence (8) | payload, back to back
    end          zeros      unused space, which replay reads as the end of the segment
"""
```

With the bad one, the reader has to find out from the code why the log exists, which changes survive a crash, and
what replay does with half a record.

`$clear-explanations` has the principles for every text. This skill adds what is special about text that lives with
code. For a tutorial or an overview of a subsystem, read both. For docstrings and comments, this one is enough.

# What to write, and what to leave out

- **Write what the code can't say:** the reason, the limits, the units, who calls it, and what breaks without it.
- **Leave out what the name and the types already say.** A small function with a clear name needs one line, or
  nothing if the project allows that. Don't list each argument only to repeat its name.
- **Say only what you know.** Find the reason in the code, its tests, its history or its design note. If it isn't
  there, ask, or say what is unknown. A made-up reason is worse than none, because people trust it.
- **Follow the project** in format and names, and in when a docstring is required. If the code around yours has poor
  docs, still write good ones for what you add or change.

**Bad:**

```python
def user_count(team: Team) -> int:
    """Get the user count.

    Args:
        team: The team.

    Returns:
        The user count.
    """
```

**Good:**

```python
def user_count(team: Team) -> int:
    """Count the users that the team pays for, so without guests."""
```

# Modules and subsystems

1. **Purpose and scope, in one line:** what the module does, and who calls it.
2. **Why before how:** the problem that the code exists to handle. One sentence of why explains every rule after it.
3. **One worked example with real sizes, types and counts.** Use the same example in the design note, the docstrings
   and the tests.
4. **The thing itself:** a table of shapes or fields, a layout of bytes, or the SQL that the code makes. Keep it short
   enough to check by eye.
5. **Each rule with the name of the code that enforces it:** "a write that times out fails to the caller
   (`retry_policy`)". Then a reviewer can check that both agree.
6. **One word for each concept,** also across code, tests and error messages.
7. **What a thing is, and not only what it isn't:** "the log holds every change until the next checkpoint", and not
   "the log is not a cache". Keep a negative that states a real limit, such as "a page write can tear".

# Classes, functions and smaller parts

| Part | Say |
| --- | --- |
| Class | what it stands for, who owns it and how long it lives, and what is always true about it, with the method that keeps it true |
| Function | the result, in the words of the domain; then units, valid ranges, errors and side effects, where they aren't obvious |
| Constant | what the value means, and where it comes from |
| Comment | the reason for a step, at the step |
| Test | the behaviour, in its name; in a comment, the defect that it catches, if the name doesn't show it |
| Error message | what failed, the actual values, and what to change |

```python
class Segment:
    """One 64 MiB log file, from its header to the last record that was appended.

    The writer thread owns a segment while it is the tail of the log; after that it is read-only. `tail` is the
    offset of the first free byte, and only `append` moves it.
    """


def append(segment: Segment, payload: bytes) -> int:
    """Append one record to `segment` and return its sequence number.

    The record can still be lost in a crash until the next `Segment.sync`; `commit` calls the sync. Raises
    `SegmentFull` when the record and its 16-byte frame don't fit after `segment.tail`.
    """
```

**Bad:**

```python
RECORDS_OFFSET = 24  # the records offset

i += 1  # skip one


def test_replay_2(): ...


raise SegmentFull("record too large")
```

**Good:**

```python
# After the segment header: magic (8 bytes), segment number (8), first sequence number (8).
RECORDS_OFFSET = 24

i += 1  # The first record repeats the last one of the segment before, so that replay can check the order.


def test_replay_stops_at_a_half_written_record(): ...


raise SegmentFull(
    f"record needs {needed} bytes, but segment {n} has {free} left: start a new segment"
)
```

# Docs that stay true

A docstring or a comment describes the code as it is, for a reader in a year who has never seen the pull request. The
commit and the pull request tell the story of the change.

- When you change code, rewrite its docs as if it had always worked that way.
- Leave out words about the past ("previously", "now", "no longer", "instead of"), and things that pass: pull request
  and ticket numbers, phases of a plan, names of branches, and "for now".
- If something is temporary, say who needs it and what has to happen before it can go: "delete when every reader
  parses version 2 segments".

**Bad:** `# Now uses the checksum instead of the length, see #212.`

**Good:** `# The checksum finds a half-written record. The length alone can look right.`

# Examples that people find

- Put the example where people look first: in the docstring, or in a tutorial that the module's docstring names by its
  path.
- Name a script after what it shows, such as `examples/wal_replay.py`.
- Use the numbers of the docstring in the tests. Then the tests check the docs, and one search finds both.
- Run the code of a tutorial in a test. Code that nothing runs goes out of date.
- If AI agents have to use an API, add one line to the nearest `AGENTS.md` that leads to its tutorial.

# Before you finish

Give a subagent the docs without the code. Ask it what breaks without this code, how it would call it, and what it had
to guess. Fix each place where it guessed. If you can't start one, answer the questions yourself.

Then check the docs against the code:

- [ ] Each name, number, unit and error in the docs is in the code.
- [ ] Each reason comes from somewhere, and I made none up.
- [ ] No line only repeats a name or a type.
- [ ] Each error message says what to change.
- [ ] Nothing tells the story of the change.
