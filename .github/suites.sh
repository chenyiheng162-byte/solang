#!/bin/bash
# Run the test suites of the other targets and write the sorted names of the failing tests to $1.
# Exits with 1 if a test binary did not report a result, so that a build failure is not "no failures".
set -uo pipefail
log=$(mktemp)
cargo test --all-features --test codegen --test contract --test solana --test polkadot --no-fail-fast 2>&1 | tee "$log"
[ "$(grep -c '^test result: ' "$log")" = 4 ] || { echo "expected four test binaries to run"; exit 1; }
sed -n -E 's/^test (.*) \.\.\. FAILED$/\1/p' "$log" | sort > "$1"
echo "failing tests:"; cat "$1"
