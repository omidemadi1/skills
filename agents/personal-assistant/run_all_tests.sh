#!/usr/bin/env bash
# Runs every skill's tests. Exits non-zero if any skill fails.
set -u
cd "$(dirname "$0")/skills" || exit 1
status=0
for dir in */; do
  name="${dir%/}"
  if [ -d "$name/tests" ]; then
    echo "== $name"
    (cd "$name" && python3 -m unittest discover tests) || status=1
  fi
done
exit $status
