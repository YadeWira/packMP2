# Safety and robustness

## What the decoders do with bad input

The three decoders, `u` (MP1/MP2 to um2), `p` (um2 to MP1/MP2) and `d` (TCAM2 or zpaq stream to um2), check the
lengths, counts and indexes that the input supplies and refuse a corrupt or truncated file with a message and a
non-zero exit code (see [Using packMP2](Using-packMP2)). Since v0.8.5:

- `p` refuses a bit-allocation code past the end of its table, a frame header with a bitrate or sampling rate that
  `u` never writes, and a frame length that would not fit the 1792-byte frame buffer.
- The bit reader and writer never touch bytes past the frame buffer; a frame that asks for more bits than it can hold is
  refused by the existing "too many bits" check.
- A truncated TCAM2 header is refused.

## Fuzz results

`tests/fuzz.py` mutates the input of each decoder (bit flips, runs of random bytes, truncation, insertion, deletion,
zeroing and 0xFF runs) and runs it under a sanitizer build (ASAN and UBSAN, `-fno-sanitize-recover`). The seeds are real
MP1 and MP2 files, their um2, and their TCAM2 from both the zstd and the zpaq backend. A result is "ok" (decoded) or
"rejected" (non-zero exit with a message); a signal, a hang over 60 s or a sanitizer report is a failure.

| Version | Mutated inputs | Failures |
|---|---|---|
| v0.8.4 and earlier | 7,200 | **205**, all in `p`: out-of-bounds reads of a global table, an access past the frame buffer, undefined left shifts |
| v0.8.5 | 100,000 (2026-12-17) | **0** crashes, hangs or memory errors |

The script found on v0.8.4 what it was meant to find, so the 0 is not a silent instrument. The out-of-bounds read/write
fixed in v0.8.5 was reachable from a crafted um2, and a crafted TCAM2 can carry one; packMP3 reaches the same code for a
`.pm3` holding a Layer I/II stream.

The sanitizer build still reports, in 5 of 100,000 `d` inputs, one undefined shift inside libzpaq's JIT
(`vendor/zpaq/libzpaq.cpp:3935`), triggered when a crafted zpaq stream asks for a model of 2^33 bytes. The normal build
rejects each of those with `zpaq: archive corrupted` or `unexpected end of file`; `tests/fuzz.py` ignores that one line.
Allocation failures (a stream that declares a huge size) are reported as errors, not crashes.

## What it does not do

- **It does not repair damaged files.**
- **There is no checksum.** A TCAM2 damaged in the payload can decode, without any error, to a different um2 and so to a
  different MP2. If you cannot recreate the audio, verify with `x --verify` before deleting the original.
- **The zpaq decoder is third-party code** (libzpaq 7.12, vendored unchanged) that interprets the model description inside
  the stream. We restrict nothing there; we tested it with the fuzz above.
- Reading a crafted input can still ask for a lot of memory before it fails; the failure is an error, not a crash.

See [SECURITY.md](https://github.com/YadeWira/packMP2/blob/master/SECURITY.md) to report a vulnerability.
