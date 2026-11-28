#!/bin/bash
# Runs every browser test; exits non-zero if any prints FAIL or crashes.
cd "$(dirname "$0")"; bad=0
for f in $(ls run*.py | sort -V); do
  out=$(timeout 300 python3 "$f" 2>&1); n=$(echo "$out" | grep -c '^PASS'); f2=$(echo "$out" | grep -cE '^FAIL|Traceback|ERRORS: \[.+\]')
  echo "$f: $n passed, $f2 problems"; if [ "$f2" != 0 ]; then echo "$out" | grep -E '^FAIL|Error|ERRORS' | head -5; bad=1; fi
done
exit $bad
