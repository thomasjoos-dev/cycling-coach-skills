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
cp templates/project-instructions.md skills/cycling-coach-intake/project-instructions.md
# The project instruction must not repeat the shared rules: one source for each rule.
dup=$(sed '1,/^---$/d' templates/project-instructions.md | grep -v '^\s*$' | grep -F -x -f - rules.md || true)
[ -z "$dup" ] || { echo "project-instructions.md repeats lines of rules.md:" >&2; echo "$dup" >&2; exit 1; }
for dir in skills/cycling-coach-*/; do
  cmp -s rules.md "$dir/rules.md" || { echo "rules.md out of sync in $dir" >&2; exit 1; }
done
python3 -B skills/cycling-coach-rider-profile/scripts/test_rider_profile.py
rm -f dist/*.zip
mkdir -p dist
cd skills
for dir in cycling-coach-*/; do
  name="${dir%/}"
  zip -qr "../dist/$name.zip" "$name" -x "*/test_*.py" "*/__pycache__/*" "*.DS_Store"
done
echo "Built $(ls ../dist/*.zip | wc -l | tr -d ' ') skill zips in dist/"
