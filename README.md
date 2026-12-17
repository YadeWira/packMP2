# packMP2

packMP2 recompresses MPEG audio Layer II (MP2) and Layer I (MP1) losslessly. On the 140 MP1/MP2 files of
our test corpus it accepts (53.9 MB) the output is **81.6 % of the original** at its best setting and 84.1 % at the
setting packMP3 uses, and it decodes back to the original file, bit for bit. See [Benchmarks](docs/wiki/Benchmarks.md).

> **Maintenance only.** This repository only receives maintenance updates (bug and security fixes).
> Its successor is **[PMPA](https://github.com/YadeWira/PMPA)**, more robust and more secure;
> new development happens there.

packMP2 is the MP1/MP2 engine of [packMP3](https://github.com/YadeWira/packMP3): packMP3 links it as a library.
The command line here is a development tool that exposes the pipeline stages; for everyday use, use packMP3.

**Platforms:** Linux x64, Windows x64 and x86 (static builds).
[![Release](https://img.shields.io/github/v/release/YadeWira/packMP2)](https://github.com/YadeWira/packMP2/releases)
[![Wiki](https://img.shields.io/badge/docs-wiki-blue)](https://github.com/YadeWira/packMP2/wiki)

## Quick use

```
packmp2 x -i song.mp2 -o song.out.mp2 --zpaq 4 --verify     # whole pipeline, checks the round trip
packmp2 u -i song.mp2 -o song.um2                            # MP2 -> um2 (reordered frames)
packmp2 c --zpaq 4 -i song.um2 -o song.tcam2                 # um2 -> TCAM2 (compressed)
packmp2 d -i song.tcam2 -o song.um2 && packmp2 p -i song.um2 -o song.mp2    # and back
```

## The guarantee

`p` (pack) returns the exact original bytes: audio frames, ID3 tags and any other data before the first
or after the last frame. A file that cannot be stored losslessly is **refused** by `u` (exit code 4) with the
reason, so a caller can keep it verbatim; it is never changed silently. Checked on 148 MPEG audio files of the corpus:
140 exact, 8 refused, 0 silent losses (`tests/regress.sh`).

What is refused: free-format streams (bitrate index 0), bytes between two frames, a frame whose stored CRC or header
fields do not rebuild to the same bytes. MP3 (Layer III) is not handled here; that is packMP3.

## Install

Download from [Releases](https://github.com/YadeWira/packMP2/releases):

| File | Target |
|---|---|
| `packmp2_linux_x64` | Linux 64-bit (static) |
| `packmp2_win64.exe` | Windows 64-bit (static) |
| `packmp2_win32.exe` | Windows 32-bit (static) |
| `libpackmp2_linux_x64.a`, `libpackmp2_win64.a`, `libpackmp2_win32.a` | static libraries and `src/lib/packmp2.h` |
| `packmp2_<version>_amd64.deb` | Debian/Ubuntu: `/usr/bin/packmp2`, `/usr/lib/libpackmp2.a`, header |

Check with `packmp2 -V`.

## Usage

```
packmp2 <command> [options]
```

| Command | Meaning |
|---|---|
| `u`, `unpack` | MP1/MP2 -> um2 |
| `p`, `pack` | um2 -> MP1/MP2 |
| `c`, `compress` | um2 -> TCAM2 |
| `d`, `decompress` | TCAM2 -> um2 |
| `x`, `pipe` | all four stages in a row |

| Option | Meaning |
|---|---|
| `-i F`, `-o F` | input and output file (default stdin and stdout) |
| `-q` | quiet |
| `--zpaq N` | zpaq context mixing, level 1-5 (default is zstd with a trained dictionary) |
| `-l N` | zstd level 1-9 |
| `-O` | optimized um2 (SCFSI packing and scalefactor deltas) |
| `--verify` | after `x`, check the round trip byte for byte |
| `-b`, `-s` | timing and ratio; detailed statistics |
| `--list F` | metadata of an um2 file or a zstd-backend TCAM2 file (not of a zpaq stream) |
| `--test-all DIR` | batch test every MP2 in a folder (`--csv` for a table) |
| `-V`, `-h` | version; help |

Exit codes: **0** ok, **1** usage, I/O, compression or decompression failure, **4** `u` refused the file,
**5** `p` refused the um2. More in [Using packMP2](docs/wiki/Using-packMP2.md).

## Safe by design

The three decoders (`u`, `p`, `d`) check every length and index the input supplies and refuse a corrupt or
truncated file with a message instead of crashing. They were fuzzed with bit flips, truncations, insertions and
overwrites under ASAN/UBSAN: **100,000 mutated inputs, 0 crashes, 0 hangs, 0 memory errors** in v0.8.5. The same
fuzz found real out-of-bounds reads and writes in `p` in v0.8.4 and earlier (fixed in v0.8.5). packMP2 does **not**
repair damaged files and has no checksum of its own: a damaged TCAM2 can decode to a different, valid-looking MP2. The
zpaq decoder (third-party libzpaq, vendored unchanged) interprets the model description in the stream itself.
See [Safety and robustness](docs/wiki/Safety-and-robustness.md) and [SECURITY.md](SECURITY.md).

## Library

```c
#include "packmp2.h"

packmp2_opts opts = packmp2_opts_default();
opts.method = PACKMP2_METHOD_ZPAQ;
opts.level  = PACKMP2_LEVEL_GOOD;               /* 4, the level packMP3 uses */
unsigned char *out; size_t out_len; char msg[256];
if (packmp2_compress(mp2, mp2_len, &out, &out_len, &opts, msg) != 0) { /* msg says why */ }
/* out is malloc'd; free(out) */
```

Link with `-lpackmp2 -lstdc++ -lpthread`. The functions are reentrant. See [Library](docs/wiki/Library.md).

## Reporting a bug or a vulnerability

Bugs: [issues](https://github.com/YadeWira/packMP2/issues), with the file or a small sample, the command and the
output. Security problems: GitHub's **private vulnerability reporting** (Security tab), not a public issue.

## More

The [wiki](docs/wiki/Home.md) has: [Installing](docs/wiki/Installing.md), [Using packMP2](docs/wiki/Using-packMP2.md),
[What packMP2 handles](docs/wiki/What-packMP2-handles.md), [Benchmarks](docs/wiki/Benchmarks.md),
[Safety and robustness](docs/wiki/Safety-and-robustness.md), [Library](docs/wiki/Library.md),
[Platforms](docs/wiki/Platforms.md), [Building](docs/wiki/Building.md), [Source layout](docs/wiki/Source-layout.md),
[How it works](docs/wiki/How-it-works.md), [Releases](docs/wiki/Releases.md) and the [FAQ](docs/wiki/FAQ.md).

## Building

```
make                      # ./packmp2, no dependencies (zstd and libzpaq are vendored)
make lib                  # libpackmp2.a
tests/synthetic.sh        # 48 synthetic Layer I joint-stereo streams + a bad-CRC check
tests/regress.sh <dir>    # round trip of every MP1/MP2 under <dir>
```

Cross builds, the portable release flags and the sanitizer fuzz are in [Building](docs/wiki/Building.md).

## License

GNU GPL v3 (see `LICENSE`). Copyright (C) 2009-2010 Michael Henke (unpackmp2); 2026 Tovy (TCAM2, zpaq tuning).
unpackmp2 uses ideas from amp11 (Niklas Beisert), libmad (Underbit Technologies) and libtwolame (TwoLAME authors).
Vendored: zstd 1.5.7 (BSD), libzpaq 7.12 (public domain). The reference copy of lpaq8 is by Matt Mahoney and
Alexander Ratushnyak.
