# What packMP2 handles

## Taken

- **MPEG-1 and MPEG-2 (LSF) Layer II** at 16, 22.05, 24, 32, 44.1 and 48 kHz, mono, stereo, joint stereo and dual
  channel, with or without the frame CRC.
- **MPEG-1 and MPEG-2 (LSF) Layer I**, same sampling rates and channel modes. Joint stereo Layer I is checked on 24
  synthetic streams and 15 real files (see below), not on a large real corpus.
- **Data around the audio**: ID3v2/ID3v1/APE tags, RIFF headers or any other bytes before the first frame or after
  the last one are stored and returned unchanged.
- Files with a damaged first frame header: the leading bytes are kept as preamble and `u` resynchronises on the next frame.
- A truncated last frame: its bytes are kept as trailer.

## Refused (exit code 4 from `u`, nothing is written)

| Case | Why |
|---|---|
| **Free-format** streams (bitrate index 0) | the frame length is not in the header; not supported. The message says so |
| **Bytes between two frames** | the um2 format only has room before the first and after the last frame |
| A frame whose **CRC or header fields do not rebuild** to the same bytes | `u` rebuilds every frame with the real pack code and refuses on any difference, so a file is never changed silently |
| **No MPEG audio frame** in the file | not an MP1/MP2 stream |
| The input is **already an um2** | it starts with the um2 header |

Layer III (MP3) and MPEG-2.5 are not handled here; MP3 is packMP3's job.

## What was checked

- ISO Layer I test vector `fl1.mpg`, byte exact.
- 29 real Layer I files of the corpus (mono and stereo, 32/44.1/48 kHz, 64-448 kb/s, with and without CRC) and 15
  real joint-stereo Layer I files from a real encoder, byte exact.
- 24 synthetic Layer I joint-stereo streams (3 rates, 4 joint-stereo bounds, CRC on and off), written from ISO 11172-3 by
  `tests/gen_mp1_joint.py`. They round trip exact, and ffmpeg decodes each to the same audio as its plain-stereo twin,
  which checks the bit layout against an independent decoder.
- The whole MPEG audio set of the corpus: 148 files, 140 exact, 8 refused, 0 silent losses (`tests/regress.sh`).

Layer I CRC: it covers header bits 16-31 and the bit allocations as the ISO reference decoder computes them (up to the
joint-stereo bound). ffmpeg's check uses a different range in joint stereo, so a protected joint-stereo Layer I file from
an encoder that follows ffmpeg would be refused rather than altered.
