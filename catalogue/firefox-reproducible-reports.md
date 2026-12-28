---
kind: catalogue
title: "Bug reports for Firefox that carry their own test"
links:
  - https://blog.mozilla.org/en/firefox/hardening-firefox-anthropic-red-team/
  - https://red.anthropic.com/2026/firefox/
  - https://daniel.haxx.se/blog/2026/01/26/the-end-of-the-curl-bug-bounty/
patterns:
  - patterns/24-test-understanding-by-measurement
  - patterns/25-the-work-stands-without-its-author
---

# Bug reports for Firefox that carry their own test

**What it is.** In early 2026 Anthropic used Claude to look for security bugs
in Firefox. Mozilla fixed 22 vulnerabilities from it, 14 of high severity. In
the same months the curl project stopped paying for reports, because fewer
than one in twenty was real, and many were written with AI.

**Structure.** Each report came with a minimal test case that makes the bug
happen.

**Why it works.** The agent could test its own guess before anybody read it,
and Mozilla could check each report quickly.
Experts reviewed the reports too.
