# packMP2

packMP2 recompresses MPEG audio Layer II (MP2) and Layer I (MP1) losslessly. On the 140 MP1/MP2 files of our test
corpus it accepts (53.9 MB), the output is **81.6 % of the original** at its best setting (zpaq level 5) and 84.1 % at
level 4, the one packMP3 uses; it decodes back to the original file, bit for bit. Measured with v0.8.5, see
[Benchmarks](Benchmarks).

```
packmp2 x -i song.mp2 -o song.out.mp2 --zpaq 4 --verify     # whole pipeline, checks the round trip
packmp2 u -i song.mp2 -o song.um2                            # MP2 -> um2
packmp2 c --zpaq 4 -i song.um2 -o song.tcam2                 # um2 -> compressed
```

> **Maintenance only.** This repository only receives maintenance updates (bug and security fixes).
> Its successor is **[PMPA](https://github.com/YadeWira/PMPA)**, more robust and more secure;
> new development happens there.

packMP2 is the MP1/MP2 engine of [packMP3](https://github.com/YadeWira/packMP3), which links it as a library.
The command line is a development tool that exposes the pipeline stages (`u`, `p`, `c`, `d`, `x`); it does not follow
the `a`/`x` command line of packMP3, packJPG and packPNG.

## Pages

[Installing](Installing) · [Using packMP2](Using-packMP2) · [What packMP2 handles](What-packMP2-handles) ·
[Benchmarks](Benchmarks) · [Safety and robustness](Safety-and-robustness) · [Reporting bugs](Reporting-bugs) ·
[Library](Library) · [Platforms](Platforms) · [Building](Building) · [Source layout](Source-layout) ·
[How it works](How-it-works) · [Releases](Releases) · [FAQ](FAQ)
