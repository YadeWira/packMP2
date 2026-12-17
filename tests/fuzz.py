#!/usr/bin/env python3
"""Mutation fuzz of the three decoders: unpack (mp2 -> um2), pack (um2 -> mp2), decompress (tcam2 -> um2).

usage: python3 -I tests/fuzz.py <packmp2-binary> <dir-with-mp1-mp2> [mutations-per-seed (default 500)]

Build the binary with sanitizers first, so a memory error aborts instead of passing silently:
  make clean && make CFLAGS="-O1 -g -fsanitize=address,undefined -fno-sanitize-recover=undefined -fno-omit-frame-pointer \
      -Isrc/lib -Ivendor/zstd -Ivendor/zstd/common -Ivendor/zstd/compress -Ivendor/zstd/decompress -Ivendor/zpaq \
      -DXXH_NAMESPACE=ZSTD_ -DZSTD_LEGACY_SUPPORT=0 -DDYNAMIC_BMI2=0 -DZSTD_DISABLE_ASM" \
      CXXFLAGS="-O1 -g -fsanitize=address,undefined -fno-sanitize-recover=undefined -fno-omit-frame-pointer -Ivendor/zpaq" \
      LDFLAGS="-fsanitize=address,undefined"

Every mutated input must end as "ok" (decoded) or "rejected" (non-zero exit with a message). A signal, a
timeout, or a sanitizer report is a failure and the input is kept in the failures folder.
One known report is ignored: libzpaq's JIT shifts 64 by the model size from the stream header
(vendor/zpaq/libzpaq.cpp:3935). It only fires when a crafted stream asks for a 2^33-byte model; the normal build
rejects those streams with "archive corrupted" (checked).
"""
import collections, concurrent.futures as cf, glob, os, random, shutil, subprocess, sys, tempfile

if len(sys.argv) < 3:
    sys.exit(__doc__)
P = os.path.abspath(sys.argv[1]); D = sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 500
KNOWN = 'vendor/zpaq/libzpaq.cpp:3935'
ENV = dict(os.environ, ASAN_OPTIONS='detect_leaks=0:allocator_may_return_null=1', UBSAN_OPTIONS='print_stacktrace=1')


def mutate(data, rng):
    b = bytearray(data)
    if not b:
        return bytes(b)
    k = rng.choice(['flip', 'flipmany', 'overwrite', 'trunc', 'insert', 'delete', 'zero', 'ff'])
    if k == 'flip':
        for _ in range(rng.randint(1, 4)):
            b[rng.randrange(len(b))] ^= 1 << rng.randrange(8)
    elif k == 'flipmany':
        for _ in range(rng.randint(5, 60)):
            b[rng.randrange(len(b))] ^= 1 << rng.randrange(8)
    elif k == 'overwrite':
        i = rng.randrange(len(b)); n = rng.randint(1, 64)
        b[i:i + n] = bytes(rng.randrange(256) for _ in range(n))
    elif k == 'trunc':
        b = b[:rng.randrange(len(b))]
    elif k == 'insert':
        i = rng.randrange(len(b)); b[i:i] = bytes(rng.randrange(256) for _ in range(rng.randint(1, 32)))
    elif k == 'delete':
        i = rng.randrange(len(b)); del b[i:i + rng.randint(1, 64)]
    elif k == 'zero':
        i = rng.randrange(len(b)); n = rng.randint(1, 128); b[i:i + n] = bytes(n)
    else:
        i = rng.randrange(len(b)); n = rng.randint(1, 32); b[i:i + n] = b'\xff' * n
    return bytes(b)


def main():
    work = tempfile.mkdtemp(prefix='packmp2-fuzz-')
    fails = os.path.join(os.getcwd(), 'fuzz-failures'); os.makedirs(fails, exist_ok=True)
    cands = sorted(f for f in glob.glob(D + '/**/*', recursive=True)
                   if f.lower().endswith(('.mp1', '.mp2', '.mpa')) and 1000 < os.path.getsize(f) < 150000)
    mp1 = [f for f in cands if f.lower().endswith('.mp1')][:3]
    mp2 = [f for f in cands if not f.lower().endswith('.mp1')][:3]
    seeds = []                                   # (command, label, bytes)
    for i, f in enumerate(mp1 + mp2):
        um = '%s/s%d.um2' % (work, i)
        if subprocess.run([P, 'u', '-q', '-i', f, '-o', um], capture_output=True).returncode != 0:
            continue
        seeds.append(('u', 'mp%d' % i, open(f, 'rb').read()))
        seeds.append(('p', 'um2_%d' % i, open(um, 'rb').read()))
        for tag, opt in (('zs', []), ('zp', ['--zpaq', '4'])):
            out = '%s/s%d.%s' % (work, i, tag)
            if subprocess.run([P, 'c', '-q'] + opt + ['-i', um, '-o', out], capture_output=True).returncode == 0:
                seeds.append(('d', '%s_%d' % (tag, i), open(out, 'rb').read()))
    if not seeds:
        sys.exit('no usable seed files in ' + D)
    jobs = []
    for cmd, label, data in seeds:
        rng = random.Random(sum(map(ord, cmd + label)))
        jobs += [(cmd, label, i, mutate(data, rng)) for i in range(N)]

    def run(j):
        cmd, label, i, data = j
        tmp = '%s/%s_%s_%d' % (work, cmd, label, i); open(tmp, 'wb').write(data)
        err = ''
        try:
            r = subprocess.run([P, cmd, '-q', '-i', tmp, '-o', '/dev/null'], capture_output=True, timeout=60, env=ENV)
            err = r.stderr.decode('latin1')
            if r.returncode < 0:
                res = 'signal%d' % -r.returncode
            elif ('AddressSanitizer' in err and 'failed to allocate' not in err) or 'runtime error' in err:
                res = 'known' if KNOWN in err else 'sanitizer'
            else:
                res = 'ok' if r.returncode == 0 else 'rejected'
        except subprocess.TimeoutExpired:
            res = 'hang'
        if res in ('sanitizer', 'hang') or res.startswith('signal'):
            keep = '%s/%s_%s_%d' % (fails, cmd, label, i); shutil.move(tmp, keep); open(keep + '.txt', 'w').write(err[:3000])
        else:
            os.unlink(tmp)
        return cmd, res

    cnt = collections.defaultdict(collections.Counter)
    with cf.ThreadPoolExecutor(max(4, (os.cpu_count() or 4))) as ex:
        for cmd, res in ex.map(run, jobs):
            cnt[cmd][res] += 1
    bad = 0
    for cmd in sorted(cnt):
        print(cmd, dict(cnt[cmd]), 'total', sum(cnt[cmd].values()))
        bad += sum(n for r, n in cnt[cmd].items() if r not in ('ok', 'rejected', 'known'))
    print('failures: %d' % bad)
    sys.exit(1 if bad else 0)


main()
