---
name: code-docs
description: Write or review the documentation that lives with code - module, class, and function docstrings, constants, comments on non-obvious rules, test names, error messages, subsystem overviews, and tutorials with runnable examples. Use when adding a module or subsystem, documenting a new API or invariant, writing a tutorial, reviewing whether a change explains why its code exists, or keeping docs timeless, without history words such as moved from, now, or no longer. For other documents, use clear-explanations.
license: Apache-2.0
metadata:
  author: Mihailo Milenković
  version: "1.0"
---

# Code docs

Write documentation that a reader, human or agent, can act on without reading the implementation first.

`$clear-explanations` has the principles that hold for every text, such as an example before the rule, one name for
one thing, and leaving out what the reader doesn't need. This skill adds what is special about text that lives with
code. For a tutorial or an overview of a subsystem, read both. For docstrings and comments, this one is enough.

## Modules and subsystems

1. **One line of purpose and scope**: what the module does and who calls it.
2. **Why before how**: name the assumption or failure that the code exists to handle. One sentence of why
   explains every rule that follows it.
3. **One worked example with real numbers** from a real use: real sizes, types, and counts. Use the same
   example in the design note, the docstrings, and the tests.
4. **The artifact itself**: a shape or field table, a byte or memory layout, the SQL or IR that the code emits.
   Keep it short enough to check by eye.
5. **Each rule with the symbol that enforces it**: "a write that times out fails to the caller (`retry_policy`)".
   A reader can go from the rule to the code, and a reviewer can check that both agree.
6. **One word for each concept**, also across code, docs, tests, and error messages.
7. **Say what a thing is and does**: describe it by its role, place, and effect ("the log holds every change
   until the next checkpoint"). A definition by contrast ("the log is not a cache") leaves the reader to guess
   what it is. A negative that states a real limit is useful ("a page write cannot be atomic on this disk"):
   keep it when it explains a rule.

## Classes, functions, constants, comments, tests, and errors

The same standard applies below the module level. Each kind of documentation answers its own questions:

- **Class docstring:** what the class represents and who owns it; its lifetime and state; each invariant, and the
  method that keeps it.
- **Function or method docstring:** a first line that says the result in domain terms; the arguments with units,
  shapes, and valid ranges; the result; each error and when it is raised; side effects (state, I/O, mutation). For
  a transform that is not obvious, one example of input and output.
- **Constant:** what the value means and where it comes from.
- **Inline comment:** the reason or the rule behind a step, at the step.
- **Test:** a name that states the behavior. A comment names the defect that the test catches, when the name does
  not show it.
- **Error message:** what failed, the actual values, and what to change.

Examples:

```python
# Records start after the 24-byte segment header: magic (8), segment number (8), first sequence number (8).
RECORDS_OFFSET = 24


def append(segment: Segment, payload: bytes) -> int:
    """Append one record to `segment` and return its sequence number.

    The record is in the page cache until the next `Segment.sync`; `commit` calls the sync. Raises
    `SegmentFull` when the record and its 16-byte frame do not fit in the space after `segment.tail`.
    """


class Segment:
    """One 64 MiB log file, from its header to the last record that was appended.

    The writer thread owns a segment while it is the tail of the log; after that it is read-only. `tail` is the
    offset of the first free byte, and only `append` moves it.
    """


raise SegmentFull(f"error: record of {len(payload)} bytes needs {needed} bytes, segment {n} has {free} left")
```

Keep the steps in the code and the history in commits and PRs; the docs give the reasons and the rules.

Hold new and changed code to this standard even where the surrounding code has short or no docs. Match the
local style in naming and structure, and write docs as complete as the code needs.

## Timeless docs

This is the rule for text in and beside the code. For other documents, `$clear-explanations` has it under
"When people will read it later".

A docstring or comment describes the code as it is, and stays true until the code changes. Write it so that a
reader in a year, who has never seen the PR, finds it correct:

- When you change code, rewrite its docs to describe the new behavior on its own terms, as if it had always
  worked that way. Leave out the old behavior and the comparison with it ("instead of", "unlike before"); the
  commit message and the PR say what changed and why.
- Describe the current behavior. History words ("previously", "now", "no longer", "new", "after the refactor")
  describe a change; keep that in commits and PRs.
- Leave out transient state: PR and ticket numbers, plan phases, branch names, owners' plans, and "for now".
- A temporary bridge names its consumer and the condition that removes it ("delete when every reader parses
  version 2 segments"), so the condition stays checkable from the code.

## Findable examples

An example helps only if a reader finds it when they need it:

- Put the example where the reader looks first: in the docstring of the API that it shows, or in a tutorial that
  the module docstring names by path.
- Name an example script after the API that it shows (`examples/wal_replay.py` for log replay), and include it in
  the tutorial.
- Reuse the docstring's example numbers in the tests, and name each test after the behavior. A search for the API
  then finds the docstring, the tutorial, the example script, and the tests together.

## Workflow

1. Before you write code for a non-trivial subsystem, write or find its design note, and settle the vocabulary
   and one worked example there.
2. Write the module docstring from the design note: purpose, why, example, artifact, rules.
3. Write tests that use the same example, so the numbers in the docs are checked.
4. For an API that others must adopt, add a tutorial whose code is a runnable script that a test executes. Code
   in Markdown that nothing runs goes stale.
5. Optional: when agents must adopt an API, add a one-line route to its tutorial in the nearest agent
   instructions file (`AGENTS.md`). Use this for APIs that need enforcement; most docs need only the docstring
   and tutorial.

## Example

A module docstring that follows these rules:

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

Compare it with a docstring that says only "WAL helpers." The reader then has to find out from the code why the
log exists, which calls are durable, and what replay does with a torn record.

## Review checklist

- Does the module docstring say what breaks without this code?
- Is there one concrete example with real numbers, and do the tests use it?
- Does each rule name the function, pass, or check that enforces it?
- Are the terms the same in the code, docs, tests, and error messages?
- Does any tutorial code run in a test?
- Does each description say what a thing is and does?
- Do the docs stay true without the PR: no past behavior, history words, PR or ticket numbers, plan phases, or
  "for now"?
- Can a reader find each example from the API's docstring or module docstring?
- Does each public class and function state its contract: arguments, result, errors, and side effects?
- Does each non-obvious step, constant, and test say its reason or the defect it catches?
- Does each error message give the actual values and what to change?
- Are the docs as complete as the code needs, whatever the surrounding code does?
- Is the prose plain: short sentences, active voice, every sentence useful?
