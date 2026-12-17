# How it works

```
mp2 ──[unpack]──> um2 ──[zstd + dictionary, or zpaq]──> compressed
                   │
                   └──[pack]──> mp2   (byte for byte)
```

## 1. unpack: MP1/MP2 to um2

An MPEG audio frame mixes its fields: header, bit allocations, scale factors, then the samples, all packed at bit level.
`unpack` parses each frame (Layer I and II, MPEG-1 and MPEG-2 LSF) into its fields (header, bit allocations, scale factors,
samples) and serializes them grouped by kind across the frames of a block (up to 4096 frames). Fields of the same kind are
statistically alike, which a generic compressor can exploit; this reordering is what moves `xz -9e` from 94.5 % to 83.8 % (see [Benchmarks](Benchmarks)).

Bytes outside the audio frames (ID3 tags, a RIFF header, padding before the first frame, a truncated last frame) are stored
as a preamble and a trailer. The um2 format has no room for bytes between two frames, so `unpack` refuses such a file.

`unpack` rebuilds every frame with the real pack code before accepting it. If the rebuilt bytes differ (a wrong CRC, an
odd header bit), it refuses the file. That check is what makes the round trip exact by construction, not by hope.

## 2. compress: um2 to TCAM2

Two backends:

- **zstd with a trained dictionary** (the default): the dictionary (about 110 KB, retrained on 24 MP2 samples in v0.8) is embedded in the binary. Very fast, about 93 % on the corpus.
- **zpaq context mixing** (`--zpaq N`): five ZPAQL methods tuned for um2 data. Level 3 is the fastest (BWT, one ISSE, mixer),
  4 is the balance (BWT, a 256-context component, two ISSE), 5 is the best (adds MATCH, sparse contexts, an `mm16` component and SSE).

`-O` first applies two um2 transforms (SCFSI packing and scale-factor deltas).

The library's output is a TCAM2 container (magic `TCAM2`, a stored flag, the original size, the payload) for zstd, a bare
zpaq stream for zpaq, or a `RAW2` wrapper (10-byte header) when compression would not make the data smaller.
`packmp2_decompress` recognises each by its magic.

## 3. pack and decompress

`decompress` returns the um2; `pack` reads the fields back in the same grouping and writes the frames, copying the
preamble, the filler bytes inside frames and the trailer. The result is the original file.
