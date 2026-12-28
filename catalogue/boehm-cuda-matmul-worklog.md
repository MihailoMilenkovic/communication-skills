---
kind: catalogue
title: "Simon Boehm's CUDA matmul worklog"
links:
  - https://siboehm.com/articles/22/CUDA-MMM
patterns:
  - patterns/04-show-only-what-changed
---

# Simon Boehm's CUDA matmul worklog

**What it is.** "How to Optimize a CUDA Matmul Kernel for cuBLAS-like
Performance: a Worklog" (2022).

**Structure.** A ladder of kernels. Each step makes one change, explains it
with a diagram, and measures it: from a naive kernel at 1.3% of cuBLAS to
warptiling at 93.7%.

**Why it works.** One change and one measurement per step. The reader can
stop at any rung and still hold a complete, tested idea.
