# Benchmarks

**What was measured.** The 140 MPEG audio files (44 MP1, 96 MP2; 53.9 MB) of our test corpus that `u` accepts, out of 148
(the other 8 are refused, see [What packMP2 handles](What-packMP2-handles)). For every file: `packmp2 u`, then
`packmp2 c [--zpaq N]`; the figure is the size of the compressed output over the size of the original, summed over the
files. Version v0.8.5, 2026-12-17, Intel Xeon E5-2697A v4 (2.6 GHz), 16 jobs in parallel, Linux x64.
The time is the summed wall-clock of the `c` runs of each method (so it is slightly inflated by the parallel load).

## By method

| Method | MP1 (44 files, 9.8 MB) | MP2 (96 files, 44.2 MB) | All (140 files) | Time for all | Speed |
|---|---|---|---|---|---|
| zstd with trained dictionary (default) | 89.5 % | 93.6 % | **92.8 %** | 1.2 s | ~45 MB/s |
| `--zpaq 3` | 77.7 % | 87.8 % | **86.0 %** | 29.8 s | ~1.8 MB/s |
| `--zpaq 4` (packMP3 uses this) | 75.3 % | 86.0 % | **84.1 %** | 43.9 s | ~1.2 MB/s |
| `--zpaq 5` | 71.2 % | 83.9 % | **81.6 %** | 237.4 s | ~0.23 MB/s |

Level 5 gains 2.5 points over level 4 for about 5 times the time.

## Against generic tools, same files

| Pipeline | All |
|---|---|
| `zstd -19 --long=27` on the original MP1/MP2 | 94.6 % |
| `xz -9e` on the original | 94.5 % |
| `zstd -19 --long=27` on the um2 | 88.6 % |
| `xz -9e` on the um2 | 83.8 % |
| packMP2 zstd + dictionary | 92.8 % |
| packMP2 `--zpaq 4` | 84.1 % |
| packMP2 `--zpaq 5` | 81.6 % |

Commands: `xz -9e -c`, `zstd -19 -c --long=27` (xz 5.8.3, zstd 1.5.7), on the original file and on the output of
`packmp2 u`. The transform is what matters: a generic compressor reaches only 94.5 % on the raw file and 83.8 % on the um2, about 11
points better. `xz -9e` on the um2 (83.8 %) is close to packMP2 level 4 (84.1 %) and level 5 is 2.2 points better. The zstd
dictionary is the choice when speed matters: it costs about 9 points of ratio and runs about 35 times faster than level 4.

## Older figures

The original unpackmp2 documentation reports, on one 125.8 MB file: `unpackmp2 | lpaq8 -5` 84.0 %, `7z` LZMA ultra
89.4 %, Bzip2 90.3 %, PPMd 91.4 %, and `lpaq8 -5` without the transform 93.5 % (not re-measured here).
