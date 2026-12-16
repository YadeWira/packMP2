#!/bin/bash
# Synthetic Layer I joint-stereo streams (CRC on and off, 32/44.1/48 kHz, all four bounds) must roundtrip
# byte-exact, and a frame whose CRC does not match what pack recomputes must be refused, never silently altered.
D="$(cd "$(dirname "$0")" && pwd)"; P="$D/../packmp2"; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; fail=0
python3 -I "$D/gen_mp1_joint.py" "$T" >/dev/null || { echo "generator failed"; exit 1; }
"$D/regress.sh" "$T" | tee "$T/out.txt" | tail -1
grep -q "exact=48 refused=0 silent_loss=0" "$T/out.txt" || { echo "FAIL: joint-stereo roundtrip"; fail=1; }
python3 -I - "$T" <<'PY'
import sys
d=bytearray(open(sys.argv[1]+'/j_44100_ext1_crc1.mp1','rb').read())
d[5*484+4]^=0x5A                               # break the CRC of frame 5 (44.1 kHz, 448 kb/s, no padding: 484 bytes)
open(sys.argv[1]+'/badcrc.mp1','wb').write(d)
PY
if "$P" u -q -i "$T/badcrc.mp1" -o "$T/x.um2" >/dev/null 2>&1; then
  "$P" p -q -i "$T/x.um2" -o "$T/x.b" >/dev/null 2>&1; cmp -s "$T/badcrc.mp1" "$T/x.b" && echo "ok   bad CRC kept byte-exact" || { echo "FAIL: bad CRC silently altered"; fail=1; }
else echo "ok   bad CRC refused"; fi
exit $fail
