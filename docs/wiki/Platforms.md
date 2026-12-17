# Platforms

| Platform | Build | Tested |
|---|---|---|
| Linux x64 | static binary, static library, `.deb` (amd64) | built and tested locally at every release (`tests/synthetic.sh`, `tests/regress.sh`, `tests/fuzz.py` under ASAN/UBSAN) |
| Windows x64 | static `.exe` and library, MinGW-w64 cross build | the `.exe` is run on Windows 10 before each release |
| Windows x86 | static `.exe` and library, MinGW-w64 cross build | the `.exe` is run on Windows 10 before each release; packMP3's 32-bit build also exercises the library |

The release binaries are built without `-march=native`, for the compiler's default target (x86-64 for Linux and Windows x64,
i686 for Windows x86), so they do not depend on the build machine's CPU.
A binary built on your own machine with the default `Makefile` flags uses `-march=native` and may not run on an older CPU.

## CI

`.github/workflows/release.yml` runs on a `v*` tag: it builds the `.deb` and attaches it to the release, then notifies the
shared apt repository. It does not run the tests; they are run by hand before each release (see [Building](Building)).
The `PACK_APT_TOKEN` secret it needs is set in the repository settings.

Not tested: ARM, macOS, big-endian systems.
