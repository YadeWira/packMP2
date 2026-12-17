# Source layout

| Path | What it does |
|---|---|
| `src/main.c` | the command line: `u`, `p`, `c`, `d`, `x`, `--list`, `--test-all` |
| `src/lib/packmp2.h`, `packmp2.c` | the public C API: compress and decompress a whole file in memory; the RAW2 never-expand wrapper |
| `src/lib/unpackmp2.h` | types, tables and declarations shared by the transform code |
| `src/lib/unpack.c` | MP1/MP2 -> um2: parses each frame into fields; refuses what it cannot store losslessly |
| `src/lib/pack.c` | um2 -> MP1/MP2: rebuilds frames bit for bit; validates every index it reads |
| `src/lib/frame.c` | frame header parsing, CRC-16 |
| `src/lib/bitio.c` | bit reader and writer on the frame buffer (bounds-safe) |
| `src/lib/globals.c` | MPEG constants, allocation tables |
| `src/lib/tcam2.h`, `tcam2.c`, `tcam2_enc.c`, `tcam2_dec.c` | the TCAM2 container: zstd with a trained dictionary |
| `src/lib/tcam2_dict.h` | the trained zstd dictionary (as a C array); `tcam2_dict.h.bak` is an old copy, unused |
| `src/lib/lite_stubs.c` | stubs for the `lite` build |
| `vendor/zstd/` | zstd 1.5.7 |
| `vendor/zpaq/` | libzpaq 7.12, the C wrapper `zpaq_c.cpp` with the five tuned ZPAQL methods, and `zpaq_fast.cpp` (bench tool) |
| `tests/` | `synthetic.sh`, `regress.sh`, `fuzz.py`, `gen_mp1_joint.py` (writes the synthetic Layer I streams) |
| `reference/` | original unpackmp2 1.2 sources and zip, the lpaq8 sources, old tools; not built |
| `docs/wiki/` | the pages of this wiki |
| `makedeb.sh`, `.github/workflows/release.yml` | `.deb` packaging and the release workflow |
