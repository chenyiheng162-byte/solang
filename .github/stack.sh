#!/bin/bash
# stack.sh <PR>...: merge the named upstream pull requests, in order, into the current checkout.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); T=tests/soroban_testcases
cp "$here/resolve.py" "${TMPDIR:-/tmp}/resolve.py"
export GIT_AUTHOR_NAME=ci GIT_AUTHOR_EMAIL=ci@localhost GIT_COMMITTER_NAME=ci GIT_COMMITTER_EMAIL=ci@localhost
up=https://github.com/hyperledger-solang/solang.git
git fetch -q "$up" main
echo "upstream main: $(git rev-parse FETCH_HEAD)"
git merge -q --no-edit FETCH_HEAD
for n in "$@"; do
  git fetch -q "$up" "refs/pull/$n/head"
  head=$(git rev-parse FETCH_HEAD)
  if ! git merge -q --no-ff -m "stack #$n" "$head" >/dev/null 2>&1; then
    files=$(git diff --name-only --diff-filter=U)
    [ -n "$files" ] || { echo "::error::#$n: merge failed"; exit 1; }
    for f in $files; do
      case $f in
        $T/mod.rs|$T/auth.rs) python3 -I "${TMPDIR:-/tmp}/resolve.py" "$f"; git add "$f" ;;
        *) echo "::error::#$n conflicts in $f"; exit 1 ;;
      esac
    done
    git commit -q -m "stack #$n"
  fi
  echo "merged #$n $head"
done
