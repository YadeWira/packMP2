#!/bin/bash
# Roundtrip check: every file must come back byte-exact (unpack, pack, TCAM2 and back)
# or be refused by unpack with a non-zero exit. Silent loss (rc 0 but different bytes) fails.
# usage: tests/regress.sh <dir-or-files...>   (needs ./packmp2 built)
P="$(dirname "$0")/../packmp2"; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
ok=0; refused=0; bad=0
while IFS= read -r f; do
  if "$P" u -q -i "$f" -o "$T/a.um2" >/dev/null 2>&1; then
    "$P" p -q -i "$T/a.um2" -o "$T/b" >/dev/null 2>&1
    "$P" c -q -i "$T/a.um2" -o "$T/t" >/dev/null 2>&1 && "$P" d -q -i "$T/t" -o "$T/u" >/dev/null 2>&1 \
      && "$P" p -q -i "$T/u" -o "$T/b2" >/dev/null 2>&1
    if cmp -s "$f" "$T/b" && cmp -s "$f" "$T/b2"; then ok=$((ok+1)); else bad=$((bad+1)); echo "SILENT LOSS: $f"; fi
  else refused=$((refused+1)); fi
done < <(find "$@" -type f \( -iname '*.mp1' -o -iname '*.mp2' -o -iname '*.mpa' \))
echo "exact=$ok refused=$refused silent_loss=$bad"; [ $bad -eq 0 ]
