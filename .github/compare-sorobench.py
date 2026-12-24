# List the sorobench files whose result changed. Exits with 1 if a file got worse.
import json
import sys

ORDER = ["TIMEOUT", "CRASH", "HAS_FAIL", "GAP", "ONLY_OTHER", "PASS_SOME", "PASS_ALL"]


def load(path):
    with open(path) as f:
        return {r["path"]: r for r in map(json.loads, f)}


before, after = load(sys.argv[1]), load(sys.argv[2])
worse = 0
if before.keys() != after.keys():
    sys.exit("the two reports do not cover the same files")
for path in sorted(before):
    b, a = before[path], after[path]
    if (b["bucket"], b["pass"], b["fail"]) == (a["bucket"], a["pass"], a["fail"]):
        continue
    down = (
        b["bucket"] in ORDER
        and a["bucket"] in ORDER
        and (ORDER.index(a["bucket"]), a["pass"]) < (ORDER.index(b["bucket"]), b["pass"])
    )
    worse += down
    print(
        f"- `{path}`: {b['bucket']} ({b['pass']} pass, {b['fail']} fail) -> "
        f"{a['bucket']} ({a['pass']} pass, {a['fail']} fail){' WORSE' if down else ''}"
    )
    if a["bucket"] in ("CRASH", "HAS_FAIL"):
        print(f"  - {a['detail'] or a['calls']}"[:600])
print(f"{len(after)} files compared, {worse} worse")
sys.exit(worse > 0)
