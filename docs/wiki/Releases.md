# Releases

Newest first. Full notes are on the [Releases](https://github.com/YadeWira/packMP2/releases) page and in the git log.
"Format" says whether the compressed output changed: archives made by an earlier version still decompress on the newer one.
For versions before 0.8.2 it was not re-checked and is left blank.

## v0.8.5 (2026-12-17), maintenance release

No format change.

* **Security:** `p` (pack) read a table past its end for a bit-allocation code outside it (the tables have 4, 8 or 16
  entries), and a frame header with an impossible bitrate or sampling rate could make it access the frame buffer past its
  1792 bytes. Both are refused now (exit code 5). Found with the new fuzz (`tests/fuzz.py`): on v0.8.4 it reports 205
  failures in 7,200 mutated inputs, on v0.8.5 none in 100,000.
* **Messages:** the three `NOT AN MP2 FILE` refusals now say what happened. A free-format stream reads "the stream looks
  free-format (bitrate index 0), which is not supported", a file with no frame header reads "no MPEG audio frame header
  found", and an um2 given to `u` is named as such. A valid free-format MP2 used to be called "not an MP2 file".
* A truncated TCAM2 header is refused instead of shifting EOF; left shifts of EOF in `p` are defined.
* New: `tests/fuzz.py`. Docs rewritten to the OLD-PACK templates (README, this wiki, SECURITY.md).

## v0.8.4 (2026-12-16), library mode is quiet

No format change. When `unpack` refuses a file, the reason now comes back in the `msg` buffer of the library call instead
of being printed to stderr. The command line prints what it printed before.

## v0.8.3 (2026-12-16), a frame that does not rebuild is refused

No format change. A frame whose stored CRC-16 or any header field did not rebuild to the same bytes used to pass `unpack`
and come back different from `pack`, with no error. `unpack` now rebuilds every frame and refuses on a difference. On the
115 MPEG audio files of the corpus at the time: 111 exact, 4 refused, as before. Joint-stereo Layer I tests added.

## v0.8.2 (2026-12-12), Layer I and stream-structure fixes

No format change (issue #1). A stream whose first frame header does not describe a decodable frame is kept as preamble and
`unpack` resyncs on the next frame; a truncated last frame is kept as trailer; bytes between two frames are refused
instead of dropped silently. Layer I frames were parsed with the Layer II subband limit; the Layer I CRC was not written.

## Older

| Version | Date | Change |
|---|---|---|
| v0.8.1 | 2026-07-26 | hotfix: buffer overflow on files over 1 GiB (`long` to `size_t`), never-expand warning |
| v0.8 | 2026-07-23 | zstd dictionary retrained on 24 MP2 samples |
| v0.7 | 2026-07-17 | Layer I (MP1) support (not usable in practice until v0.8.2) |
| v0.6 | 2026-07-17 | thread-safe library, ZPAQL retune |
| v0.5 | 2026-07-16 | public C API, never-expand guard, zpaq backend, cross-platform libraries |
| v0.4 | 2026-07-15 | optimized mode (SCFSI packing, scalefactor deltas) |
| v0.3a, v0.3 | 2026-07-15 | TCAM2 zstd with dictionary; hotfix |
| v0.2 | 2026-07-15 | command-line switches, `--zpaq` |
| v0.1 | 2026-07-15 | unpack and pack only |
