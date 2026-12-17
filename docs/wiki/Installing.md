# Installing

Download the file for your system from [Releases](https://github.com/YadeWira/packMP2/releases):

| File | Target |
|---|---|
| `packmp2_linux_x64` | Linux 64-bit, statically linked |
| `packmp2_win64.exe` | Windows 64-bit, statically linked |
| `packmp2_win32.exe` | Windows 32-bit, statically linked |
| `libpackmp2_linux_x64.a`, `libpackmp2_win64.a`, `libpackmp2_win32.a` | static libraries; the header is `src/lib/packmp2.h` |
| `packmp2_<version>_amd64.deb` | Debian/Ubuntu: `/usr/bin/packmp2`, `/usr/lib/libpackmp2.a`, `/usr/include/packmp2.h` |
| `SHA256SUMS.txt` | checksums of the files above |

The Windows binaries need no runtime to install. On Linux, `chmod +x packmp2_linux_x64`; for the `.deb`,
`sudo dpkg -i packmp2_<version>_amd64.deb`. Release binaries are built without `-march=native`, so they do not depend on the
build machine's CPU (see [Building](Building)).

## Check the install

```
packmp2 -V                                    # prints "packMP2 v0.8.5" (or newer)
packmp2 x -i song.mp2 -o check.mp2 --verify    # prints "verify: BYTE-EXACT OK"; check.mp2 equals song.mp2
```

Compare the SHA-256 of the download with `SHA256SUMS.txt` on the release page.
