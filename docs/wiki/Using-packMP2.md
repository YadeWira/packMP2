# Using packMP2

```
packmp2 <command> [options]
```

packMP2 is primarily a library for packMP3. The command line exposes the stages of the pipeline, so it does not
share the `a`/`x`/`mix` commands or the common switches of packMP3, packJPG and packPNG. Input and output are one
file at a time (`-i`, `-o`, or stdin and stdout).

## Commands

| Command | Meaning |
|---|---|
| `u`, `unpack` | MP1/MP2 -> um2: frames split into fields and regrouped, non-audio bytes kept |
| `p`, `pack` | um2 -> MP1/MP2, byte for byte |
| `c`, `compress` | um2 -> TCAM2 (zstd with a trained dictionary, or zpaq with `--zpaq`) |
| `d`, `decompress` | TCAM2 or zpaq stream -> um2 |
| `x`, `pipe` | `u`, `c`, `d`, `p` in a row; `--verify` compares the result with the input |
| `--list F` | metadata of an um2 file or a zstd-backend TCAM2 file (a zpaq stream prints `unknown format`) |
| `--test-all DIR` | run the pipeline on every MP2 in a folder; `--csv` prints a table |
| `-V`, `--version` | print the version, exit 0 |
| `-h`, `--help` | help |

## Options

| Option | Meaning |
|---|---|
| `-i F`, `--input F` | read from F (default stdin) |
| `-o F`, `--output F` | write to F (default stdout) |
| `-q`, `--quiet` | suppress progress messages |
| `-l N`, `--level N` | zstd level 1-9 (default 1) |
| `--zpaq N` | use zpaq context mixing, level 1-5. 3 is the fastest, 4 the balance, 5 the best ratio |
| `--zpaq-method S` | a raw ZPAQL method string (advanced) |
| `-O`, `--optimized` | optimized um2: SCFSI packing and scalefactor deltas |
| `--no-dict`, `--dict FILE`, `--compare` | zstd dictionary: none, external, or compare with and without |
| `-b`, `--benchmark` | report time and ratio |
| `-s`, `--stats` | detailed statistics |
| `--verify` | after `x`, check the round trip |
| `--raw` | `c` and `d` pass the data through unchanged (testing) |
| `--csv` | CSV output |

## Examples

```
packmp2 x -i song.mp2 -o song.out.mp2 --zpaq 4 --verify
packmp2 u < song.mp2 | packmp2 c --zpaq 4 | packmp2 d | packmp2 p > song.out.mp2
tests/regress.sh ~/music            # every MP1/MP2 under the folder must come back exact or be refused
```

## Exit codes

| Code | Meaning |
|---|---|
| 0 | ok |
| 1 | usage error, I/O error, or a compression or decompression failure |
| 4 | `u` refused the file: it cannot be stored losslessly (free-format stream, bytes between frames, a frame that does not rebuild, no frame found, or the input is already an um2). The message says which |
| 5 | `p` refused the um2: not an um2 file, or corrupt |

A caller that gets 4 should keep the original file as it is; packMP3 does exactly that.

## Messages

Refusals are printed to stderr by the command line. The library does not print them: it returns the reason in the
`msg` buffer (`packmp2: unpack failed: <reason>`), and packMP3 shows it on its result line as
`stored as-is (packMP2 refused it: <reason>)`.
