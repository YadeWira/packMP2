# Reporting bugs

- **A bug** (wrong output, a crash, a refusal you think is wrong): open an
  [issue](https://github.com/YadeWira/packMP2/issues).
- **A security problem**: do not open a public issue. Use GitHub's private vulnerability reporting
  (**Security tab → Report a vulnerability**). See
  [SECURITY.md](https://github.com/YadeWira/packMP2/blob/master/SECURITY.md).

## What to attach

- The version (`packmp2 -V`) and the system.
- The exact command and its complete output, including the exit code.
- The file, or the smallest part of it that still shows the problem. For a file that is refused, `head -c 100000 file`
  is usually enough; if you cannot share the audio, `packmp2 u` prints the reason and the frame number.
- Whether the same file works with the packMP3 command line (`packMP3 a -ver file.mp2`).

This repository only receives bug and security fixes; new features are developed in
[PMPA](https://github.com/YadeWira/PMPA).
