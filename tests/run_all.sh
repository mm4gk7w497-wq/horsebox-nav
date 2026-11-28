#!/bin/bash
# Runs every browser test. A test fails if it prints FAIL, crashes, times out or exits non-zero.
cd "$(dirname "$0")"; bad=0
for f in $(ls run*.py | sort -V); do
  out=$(timeout 300 python3 "$f" 2>&1); code=$?
  n=$(echo "$out" | grep -c '^PASS'); f2=$(echo "$out" | grep -cE '^FAIL|Traceback|ERRORS: \[.+\]')
  if [ $code -eq 124 ]; then echo "$f: TIMED OUT"; bad=1; continue; fi
  if [ $code -ne 0 ] || [ "$f2" != 0 ]; then echo "$f: FAILED (exit $code, $n passed, $f2 problems)"; echo "$out" | grep -E '^FAIL|Error|ERRORS' | head -5; bad=1; continue; fi
  echo "$f: ok ($n checks passed)"
done
[ $bad -eq 0 ] && echo "ALL TESTS PASSED" || echo "SOME TESTS FAILED"
exit $bad
