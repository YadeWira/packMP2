# Building

You need `gcc`, `g++` and `make`. zstd 1.5.7 and libzpaq 7.12 are vendored in `vendor/`; nothing else to install.

```
make                # ./packmp2
make lib            # libpackmp2.a
make lite           # unpack and pack only, no compression (gcc and make)
make mingw          # Windows 32-bit cross build
make mingw64        # Windows 64-bit cross build
make mingw-lib      # Windows 32-bit static library
make mingw64-lib    # Windows 64-bit static library
make clean
```

## Release builds (portable)

The default `CFLAGS` and `CXXFLAGS` contain `-march=native`. A release must not, because the binary would use
instructions of the build machine. Override **both** (zpaq is C++, so `CXXFLAGS` matters as much as `CFLAGS`):

```
F="-Wall -O3 -fomit-frame-pointer -s -Isrc/lib -Ivendor/zstd -Ivendor/zstd/common -Ivendor/zstd/compress \
   -Ivendor/zstd/decompress -Ivendor/zpaq -DXXH_NAMESPACE=ZSTD_ -DZSTD_LEGACY_SUPPORT=0 -DDYNAMIC_BMI2=0 -DZSTD_DISABLE_ASM"
X="-Wall -O3 -fomit-frame-pointer -Ivendor/zpaq"
make clean && make CFLAGS="$F" CXXFLAGS="$X" LDFLAGS="-static"                                  # Linux
make clean && make CC=x86_64-w64-mingw32-gcc-posix CXX=x86_64-w64-mingw32-g++-posix \
     TARGET=packmp2.exe CFLAGS="$F" CXXFLAGS="$X" LDFLAGS="-static"                              # Windows x64
make clean && make CC=i686-w64-mingw32-gcc-posix CXX=i686-w64-mingw32-g++-posix \
     TARGET=packmp2.exe CFLAGS="$F" CXXFLAGS="$X" LDFLAGS="-static"                              # Windows x86
```

Use the `-posix` MinGW drivers, as packMP3 does (with the `-win32` thread model packMP3 deadlocked silently). A statically linked Linux binary
still contains AVX code in glibc's `memcpy` variants; it is chosen at run time and is not a portability problem. To check
your own code, look at the functions that contain `vpxor`/`vfmadd`: none should be in `packmp2`'s own objects.
`./makedeb.sh <version> amd64` builds the `.deb`.

## Tests

```
tests/synthetic.sh                  # 48 synthetic Layer I joint-stereo streams (3 rates, 4 bounds, CRC on/off): exact; a broken CRC is refused
tests/regress.sh <dir>              # every MP1/MP2 under <dir>: exact, or refused by `u`; any silent loss fails
python3 -I tests/fuzz.py ./packmp2 <dir> [N]   # mutation fuzz of u, p and d; build with sanitizers first
```

`tests/regress.sh` and `tests/fuzz.py` need real MP1/MP2 files; they are not in the repository. For the fuzz, build with
the sanitizer flags listed at the top of `tests/fuzz.py`, then run it on that binary. It exits 1 on any crash, hang or
sanitizer report.
