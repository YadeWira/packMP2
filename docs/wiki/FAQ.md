# FAQ

**Is it really lossless?**
Yes, by construction: `unpack` rebuilds every frame with the real pack code and refuses the file if any frame differs,
and `x --verify` compares the whole round trip. On 148 MPEG audio files of our corpus: 140 exact, 8 refused, 0 silent losses.

**Why was my file refused (exit code 4)?**
It cannot be stored losslessly in the um2 format. The message says why: a free-format stream, bytes between two frames,
a frame whose CRC or header fields do not rebuild, no MPEG audio frame, or an input that is already an um2. Keep the file as it is;
packMP3 does that automatically and reports "stored as-is".

**Does it handle MP3?**
No. Layer III is packMP3's job. packMP3 uses packMP2 for MP1 and MP2.

**Does it work on Windows?**
Yes: static `packmp2_win64.exe` and `packmp2_win32.exe` and static libraries. See [Platforms](Platforms).

**What about damaged files?**
packMP2 does not repair them. A corrupt um2 or TCAM2 is refused with a message; but there is no checksum, so damage in the
compressed payload can decode to a different file without an error. If you cannot recreate the audio, use `x --verify` before
deleting the original. See [Safety and robustness](Safety-and-robustness).

**Which level should I use?**
Level 4 (`--zpaq 4`) is what packMP3 uses: 84.1 % on the corpus. Level 5 gets 81.6 % for about 5 times the time. The default zstd
backend gets 92.8 % at about 45 MB/s. See [Benchmarks](Benchmarks).

**Does it use threads?**
The command line works on one file at a time and is single-threaded. The library is reentrant: packMP3 calls it from several
threads on different files.

**Is there a successor?**
Yes: [PMPA](https://github.com/YadeWira/PMPA). This repository only gets bug and security fixes.

**How do I report a bug or a vulnerability?**
See [Reporting bugs](Reporting-bugs): issues for bugs, private vulnerability reporting for security problems.
