# Security policy

## Reporting a vulnerability

Please do **not** open a public issue for security problems.
Use GitHub's private vulnerability reporting instead:
**Security tab → Report a vulnerability**.

Include a reproduction (a small crafted `.um2`, TCAM2 or MP2 file is ideal) and, if you have one, a patch.
We will acknowledge the report and agree on a disclosure date with you before anything is made public.

## Supported versions

The 0.8 line (latest release) receives security fixes. This repository is in maintenance mode;
its successor is [PMPA](https://github.com/YadeWira/PMPA).

## What is covered

The three decoders `u` (MP1/MP2 to um2), `p` (um2 to MP1/MP2) and `d` (TCAM2 to um2), and the library functions
that call them. Memory errors, hangs and unbounded allocations reachable from a crafted input are in scope.
Because packMP3 links packMP2, a crafted `.pm3` that carries a Layer I/II stream reaches the same code.

Not covered: damage that decodes to a different valid file (there is no checksum), and the third-party libzpaq
and zstd code (report those upstream; we vendor them unchanged).

## History

v0.8.5 fixed out-of-bounds reads and writes in `p` reachable from a crafted um2 (and so from a crafted TCAM2): a bit
allocation code past the end of its table, and a frame header whose length exceeds the frame buffer. Found by the
mutation fuzz in `tests/fuzz.py`; see [Safety and robustness](docs/wiki/Safety-and-robustness.md).
