# Library

packMP2 is built as a static library, `libpackmp2.a`, that packMP3 links. The header is `src/lib/packmp2.h`.

```c
#include "packmp2.h"

packmp2_opts opts = packmp2_opts_default();
opts.method = PACKMP2_METHOD_ZPAQ;
opts.level  = PACKMP2_LEVEL_GOOD;                 /* 4: what packMP3 uses */

unsigned char *out; size_t out_len; char msg[256];
if (packmp2_compress(mp2, mp2_len, &out, &out_len, &opts, msg) != 0) {
    fprintf(stderr, "%s\n", msg);                  /* e.g. "packmp2: unpack failed: 7 bytes of non-audio data ..." */
    /* the caller should keep the file verbatim */
}
/* out is malloc'd: free(out) */

unsigned char *back; size_t back_len;
packmp2_decompress(out, out_len, &back, &back_len, msg);      /* back == the original bytes */
```

Link with `-lpackmp2 -lstdc++ -lpthread` (libzpaq is C++). A zstd-only build (no zpaq) is available with
`-DPACKMP2_SLIM`.

## Functions

| Function | What it does |
|---|---|
| `packmp2_compress(in, in_len, &out, &out_len, &opts, msg)` | MP1/MP2 bytes -> compressed bytes. 0 on success |
| `packmp2_decompress(in, in_len, &out, &out_len, msg)` | compressed bytes -> the original bytes. 0 on success |
| `packmp2_query_original_size(in, in_len, msg)` | original size from the header, or 0 if it is not a packMP2 stream |
| `packmp2_version()` | version string |

`packmp2_opts`: `method` (`PACKMP2_METHOD_ZSTD`, `_ZPAQ` or `_AUTO`), `level` (0-5), `never_expand`
(default on: if the result would not be smaller, the data is stored verbatim in a `RAW2` wrapper with a 10-byte header).
The output of `packmp2_compress` is one of: a TCAM2 container (zstd), a zpaq stream, or the `RAW2` wrapper;
`packmp2_decompress` recognises each by its magic.

## Rules

- Every function takes a `char msg[256]` that receives a diagnostic on failure and is empty on success.
- Since v0.8.4 the library does **not** print refusals to stderr; the reason comes back in `msg`.
- The functions are reentrant and safe for concurrent calls on independent inputs (the only shared state is two
  cosmetic stderr flags). packMP3 runs them in parallel across files.
- The returned buffers are `malloc`'d; the caller frees them.
- A failure leaves nothing to free. After a failed `packmp2_compress` keep the original file; it was refused because
  it cannot be stored losslessly, not because of an error on your side.
