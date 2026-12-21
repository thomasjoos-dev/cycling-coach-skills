#!/bin/sh
# Copies the shared files into each skill folder and builds one zip per skill in dist/.
# Edit rules.md and templates/ only; the copies inside skills/ are generated.
set -eu
cd "$(dirname "$0")"
for dir in skills/cycling-coach-*/; do
  cp rules.md "$dir/rules.md"
done
cp templates/profile.md skills/cycling-coach-intake/profile-template.md
cp templates/fuel-products.md skills/cycling-coach-intake/fuel-products-template.md
for dir in skills/cycling-coach-*/; do
  cmp -s rules.md "$dir/rules.md" || { echo "rules.md out of sync in $dir" >&2; exit 1; }
done
rm -f dist/*.zip
mkdir -p dist
cd skills
for dir in cycling-coach-*/; do
  name="${dir%/}"
  zip -qr "../dist/$name.zip" "$name"
done
echo "Built $(ls ../dist/*.zip | wc -l | tr -d ' ') skill zips in dist/"
