#!/bin/sh
# The website = the built book (_book/) + the privacy page of the Windows app + its fonts.
# Used by GitHub and GitLab, and by hand before a push:  sh site/assemble.sh OUTPUT_DIR
set -eu
out="${1:?usage: sh site/assemble.sh OUTPUT_DIR}"
for f in _book/index.html _book/search.json; do
  [ -s "$f" ] || { echo "missing: $f (run python tools/build_all.py)" >&2; exit 1; }
done
[ ! -e "$out" ] || { echo "$out already exists" >&2; exit 1; }
for kind in pdf epub; do
  ls _book/*."$kind" >/dev/null 2>&1 || echo "NOTE: no .$kind in _book/; the website offers none"
done
mkdir -p "$out/fonts"
cp -R _book/. "$out/"
rm -rf "$out/kindle-preview"                 # Amazon's own preview files, hundreds of MB
find "$out" -name '*.kpf' -exec rm -f {} +
cp fonts/* "$out/fonts/"
if grep -q '@@' site/privacy.html; then      # nothing false goes online
  echo "NOTE: site/privacy.html still has @@...@@ to fill in; the page is left out"
else
  cp site/privacy.html "$out/"
fi
kb="$(du -sk "$out" | cut -f1)"
echo "website: $(find "$out" -type f | wc -l) files, $((kb / 1024)) MB"
[ "$kb" -lt 1000000 ] || { echo "over 1 GB, the limit of GitHub Pages" >&2; exit 1; }
