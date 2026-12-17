#!/bin/bash
# Runs every browser test. A test fails if it prints FAIL, crashes, times out or exits non-zero.
# Each test runs in its own process group with its output in a file, so a hung test (or a Chrome left
# behind by one) can't block the run: the group is killed after the timeout and the run goes on.
cd "$(dirname "$0")"; bad=0; tmp=$(mktemp)
for f in $(ls run*.py | sort -V); do
  t0=$(date +%s)
  setsid timeout -k 5 300 python3 "$f" >"$tmp" 2>&1 &
  pid=$!; wait $pid; code=$?
  kill -9 -- -$pid 2>/dev/null
  out=$(cat "$tmp"); secs=$(( $(date +%s)-t0 ))
  n=$(echo "$out" | grep -c '^PASS'); f2=$(echo "$out" | grep -cE '^FAIL|Traceback|ERRORS: \[.+\]')
  if [ $code -eq 124 ] || [ $code -eq 137 ]; then echo "$f: TIMED OUT after ${secs}s ($n passed)"; echo "$out" | grep -E '^(PASS|FAIL)' | tail -3; bad=1; continue; fi
  if [ $code -ne 0 ] || [ "$f2" != 0 ]; then echo "$f: FAILED (exit $code, $n passed, $f2 problems, ${secs}s)"; echo "$out" | grep -E '^FAIL|Error|ERRORS' | head -5; bad=1; continue; fi
  echo "$f: ok ($n checks passed, ${secs}s)"
done
rm -f "$tmp"
[ $bad -eq 0 ] && echo "ALL TESTS PASSED" || echo "SOME TESTS FAILED"
exit $bad
